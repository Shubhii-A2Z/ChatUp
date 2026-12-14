from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from uuid import uuid4

from a2ui.core.basic_catalog import BasicCatalog
from a2ui.core.schema import InlineCatalog, ProtocolVersion
from a2ui.inference_formats import (
    DirectJsonFormatFactory,
    to_message_dicts,
)
from a2ui.parser import A2uiPart
from a2ui.processor import A2uiGenerator, CatalogConfig


class A2UIService:
    """
    Centralizes A2UI v1.0 generation and validation for ChatUp.

    The service uses the official Basic Catalog. Each render request
    gets a fresh processor because ChatUp creates a new surface for
    each UI tool call during this phase.
    """

    def __init__(self) -> None:
        """Configure the A2UI generator and supported renderer catalog."""

        # Register the official A2UI v1.0 Basic Catalog and our Custom Catalog.
        class CustomCatalog(InlineCatalog):
            protocol_version: ProtocolVersion = ProtocolVersion.V1_0

            def to_json(self) -> dict[str, Any]:
                return self.model_dump(by_alias=True, exclude_none=True)

        custom_catalog_path = Path(__file__).with_name("a2ui_custom_catalog.json")
        custom_catalog_data = json.loads(custom_catalog_path.read_text(encoding="utf-8"))
        custom_catalog = CustomCatalog.model_validate(custom_catalog_data)

        self.catalogs = [
            BasicCatalog(ProtocolVersion.V1_0),
            custom_catalog,
        ]

        self.catalog_id = self.catalogs[0].catalog_id

        # Tell the SDK which catalogs our React renderer will support.
        # The protocol version key for v1.0 is "1.0", without a "v".
        self.renderer_capabilities = {
            "1.0": {
                "supportedCatalogIds": [catalog.catalog_id for catalog in self.catalogs]
            }
        }

        # Direct JSON is useful here because render_ui receives a
        # complete JSON payload from a LangChain tool call.
        self.generator = A2uiGenerator(
            catalogs=[
                CatalogConfig(catalog=catalog)
                for catalog in self.catalogs
            ],
            inference_format_factory=DirectJsonFormatFactory(),
        )

        # Generate the catalog and protocol instructions once.
        # build.py adds this text to the LangGraph system prompt.
        self._prompt_snippet = self._create_processor().prompt_snippet

    def _create_processor(self):
        """
        Create a request-scoped processor for our supported catalog.

        The processor provides both the generated prompt instructions
        and the parser/validator for model-produced A2UI messages.
        """

        return self.generator.create_processor(
            self.renderer_capabilities
        )

    @property
    def prompt_snippet(self) -> str:
        """Return the SDK-generated A2UI instructions for the agent."""

        return self._prompt_snippet

    def render_surface(self, ui_spec: str) -> dict[str, Any]:
        """
        Parse and validate an A2UI v1.0 surface specification.

        Args:
            ui_spec: A JSON array containing one createSurface message
                and optionally updateComponents/updateDataModel messages.

        Returns:
            A dictionary containing the generated surface ID and
            validated A2UI v1.0 wire messages.

        Raises:
            ValueError: If the submitted message structure is invalid.
            A2UI SDK errors: If the protocol or component validation fails.
        """

        # Parse the JSON supplied by the LangChain render_ui tool.
        messages = json.loads(ui_spec)

        if not isinstance(messages, list) or not messages:
            raise ValueError(
                "ui_spec must be a non-empty JSON array of A2UI messages."
            )

        surface_ids: set[str] = set()
        create_surface_count = 0
        create_surface_payload: dict[str, Any] | None = None

        allowed_message_types = {
            "createSurface",
            "updateComponents",
            "updateDataModel",
        }

        # Check the outer structure and ensure all messages refer
        # to the same surface before passing them to the SDK.
        for index, message in enumerate(messages):
            if not isinstance(message, dict):
                raise ValueError(
                    f"Message at index {index} must be a JSON object."
                )

            if message.get("version") != "1.0":
                raise ValueError(
                    f"Message at index {index} must use version '1.0'."
                )

            message_types = [
                key for key in message
                if key != "version"
            ]

            if len(message_types) != 1:
                raise ValueError(
                    f"Message at index {index} must contain exactly "
                    "one A2UI message type."
                )

            message_type = message_types[0]

            if message_type not in allowed_message_types:
                raise ValueError(
                    f"Unsupported A2UI message type: {message_type}"
                )

            payload = message[message_type]

            if not isinstance(payload, dict):
                raise ValueError(
                    f"The {message_type} payload must be a JSON object."
                )

            incoming_surface_id = payload.get("surfaceId")

            if not isinstance(incoming_surface_id, str) or not incoming_surface_id:
                raise ValueError(
                    f"The {message_type} message requires a non-empty surfaceId."
                )

            surface_ids.add(incoming_surface_id)

            if message_type == "createSurface":
                create_surface_count += 1
                create_surface_payload = payload

        if create_surface_count != 1:
            raise ValueError(
                "Each render_ui call must contain exactly one createSurface message."
            )

        if len(surface_ids) != 1:
            raise ValueError(
                "All messages in one render_ui call must refer to the same surface."
            )

        # This phase only registers the official Basic Catalog.
        # Reject messages that attempt to use an unregistered catalog.
        requested_catalog_id = create_surface_payload.get("catalogId")

        if requested_catalog_id not in (None, self.catalog_id):
            raise ValueError(
                "The requested catalog is not registered by ChatUp."
            )

        create_surface_payload["catalogId"] = self.catalog_id

        # Generate a globally unique ID rather than relying on the
        # model to avoid collisions with previously rendered surfaces.
        surface_id = f"chatup-{uuid4().hex}"

        # Update every message to use the generated surface ID.
        for message in messages:
            message_type = next(
                key for key in message
                if key != "version"
            )
            message[message_type]["surfaceId"] = surface_id

        # DirectJsonFormatFactory accepts a bare JSON array when
        # wrapped=False. The processor validates the messages and
        # their component tree against the registered catalog.
        processor = self._create_processor()

        response_parts = processor.parse_response(
            json.dumps(messages, ensure_ascii=False),
            wrapped=False,
        )

        # Extract the validated protocol message models.
        validated_messages = [
            message
            for part in response_parts
            if isinstance(part, A2uiPart)
            for message in part.a2ui
        ]

        if not validated_messages:
            raise ValueError(
                "The A2UI specification did not produce any valid UI messages."
            )

        # Convert the SDK's typed message models to JSON-ready dictionaries.
        wire_messages = to_message_dicts(validated_messages)

        return {
            "surface_id": surface_id,
            "messages": wire_messages,
        }


# Reuse one generator and catalog configuration throughout the application.
a2ui_service = A2UIService()