import json

from a2ui.core import A2uiError
from langchain.tools import tool
from pydantic import BaseModel, Field

from agents.a2ui_service import a2ui_service


class RenderUIInput(BaseModel):
    """Input schema for the ChatUp interactive UI rendering tool."""

    ui_spec: str = Field(
        description=(
            "A JSON array containing A2UI v1.0 agent-to-renderer messages. "
            "Include exactly one createSurface message and optionally "
            "updateComponents or updateDataModel messages for the same "
            "surface. Every message must have version '1.0'. The createSurface "
            "message should contain the components array and optional dataModel. "
            "Include a component with id 'root'. Use the registered Basic Catalog. "
            "Do not include Markdown fences or <a2ui-json> tags."
        )
    )


@tool("render_ui", args_schema=RenderUIInput)
def render_ui(ui_spec: str) -> str:
    """
    Validate and render an interactive A2UI v1.0 surface.

    Use this tool when the user requests an interactive form, dashboard,
    card, or other visual interface.

    The A2UI service validates the submitted component tree before
    returning protocol messages to the frontend.
    """

    try:
        # Generate a unique surface ID and validate the supplied A2UI messages.
        payload = a2ui_service.render_surface(ui_spec)

    except (A2uiError, TypeError, ValueError) as exc:
        # Return a structured error so the agent can correct its UI output
        # instead of terminating the complete chat request.
        return json.dumps(
            {
                "error": f"Unable to render the A2UI surface: {exc}"
            },
            ensure_ascii=False,
        )

    return json.dumps(payload, ensure_ascii=False)