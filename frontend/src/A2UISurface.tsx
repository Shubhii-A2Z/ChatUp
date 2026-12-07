import { useEffect } from "react";
import {
  A2UIProvider,
  A2UIRenderer,
  useA2UI,
  type Types,
} from "@a2ui/react/v0_8";
import type { A2UIMessage } from "./api";

type A2UISurfaceProps = {
  surfaceId: string;
  messages: A2UIMessage[];
  onAction?: (actionName: string, context: Record<string, unknown>) => void;
};

function A2UISurfaceInner({
  surfaceId,
  messages,
}: {
  surfaceId: string;
  messages: A2UIMessage[];
}) {
  const { processMessages } = useA2UI();

  useEffect(() => {
    if (messages.length > 0) {
      processMessages(messages as unknown as Types.ServerToClientMessage[]);
    }
  }, [messages, processMessages]);

  return <A2UIRenderer surfaceId={surfaceId} />;
}

export function A2UISurface({
  surfaceId,
  messages,
  onAction,
}: A2UISurfaceProps) {
  return (
    <div className="a2ui-surface">
      <A2UIProvider
        onAction={(event) => {
          const actionName = event.userAction?.name ?? "action";
          const context =
            (event.userAction?.context as Record<string, unknown>) ?? {};
          onAction?.(actionName, context);
        }}
      >
        <A2UISurfaceInner surfaceId={surfaceId} messages={messages} />
      </A2UIProvider>
    </div>
  );
}
