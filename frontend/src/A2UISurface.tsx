import {
  A2uiSurface as ReactA2uiSurface,
  type ReactCatalogComponent,
} from "@a2ui/react";

import type { SurfaceModel } from "@a2ui/web_core/v1_0";

type A2UISurfaceProps = {
  surface: SurfaceModel<ReactCatalogComponent> | undefined;
};

/**
 * Render one surface managed by the shared MessageProcessor.
 *
 * MessageProcessor owns the surface state. The React renderer subscribes
 * to component and data-model changes automatically.
 */
export function A2UISurface({ surface }: A2UISurfaceProps) {
  // A surface may not exist yet if its createSurface message has not arrived.
  if (!surface) {
    return null;
  }

  return (
    <div className="a2ui-surface">
      <ReactA2uiSurface surface={surface} />
    </div>
  );
}
