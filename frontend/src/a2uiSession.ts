import { renderMarkdown } from "@a2ui/markdown-it";
import type { ReactCatalogComponent } from "@a2ui/react";

import {
  MessageProcessor,
  basicCatalog,
  injectBasicCatalogStyles,
  setMarkdownRenderer,
  type ActionPayload,
} from "@a2ui/web_core/v1_0";

import { advancedCatalog } from "./a2uiCustomCatalog";

// Register the standard A2UI styles and Markdown renderer once.
injectBasicCatalogStyles();
setMarkdownRenderer(renderMarkdown);

/**
 * Create an A2UI message processor for one ChatUp conversation.
 *
 * Each conversation gets its own processor so its UI surfaces and
 * component state remain isolated from other conversations.
 *
 * @param onAction Callback invoked when a user interacts with an A2UI component.
 */
export function createA2UIProcessor(
  onAction: (action: ActionPayload) => void,
): MessageProcessor<ReactCatalogComponent> {
  return new MessageProcessor<ReactCatalogComponent>(
    [basicCatalog, advancedCatalog],
    onAction,
    {
      // Explicitly configure this processor for A2UI protocol v1.0.
      version: "1.0",
    },
  );
}
