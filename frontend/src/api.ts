import type { AgentToRendererMessage } from "@a2ui/web_core/v1_0";
const STORAGE_KEY = "chatup_user_id";

export function getStoredUserId(): string | null {
  return localStorage.getItem(STORAGE_KEY);
}

export function setStoredUserId(userId: string): void {
  localStorage.setItem(STORAGE_KEY, userId);
}

export function clearStoredUserId(): void {
  localStorage.removeItem(STORAGE_KEY);
}

async function api<T>(
  path: string,
  options: RequestInit & { userId?: string } = {}
): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  if (options.userId) {
    headers.set("X-User-Id", options.userId);
  }
  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || res.statusText);
  }
  return res.json() as Promise<T>;
}

export type Thread = {
  thread_id: string;
  title: string;
  updated_at: string | null;
};

export type ChatMessage = { role: "user" | "assistant"; content: string };

export type MemoryBucket = Record<string, unknown[]>;

/**
 * One A2UI v1.0 message sent from the backend to the renderer.
 *
 * Using the SDK type keeps the frontend aligned with the official protocol.
 */
export type A2UIMessage = AgentToRendererMessage;

export type A2UISurfacePayload = {
  surface_id: string;
  messages: A2UIMessage[];
};

export type StreamChatEvent =
  | { type: "start" }
  | { type: "token_start" }
  | { type: "token"; content: string }
  | { type: "status"; message: string }
  | { type: "tool_call"; name: string; args_summary?: string }
  | { type: "tool_result"; name: string; preview?: string }
  | { type: "a2ui"; surface_id: string; messages: A2UIMessage[] }
  | { type: "e2b_status"; enabled: boolean; message: string }
  | { type: "job_started"; job: string }
  | { type: "job_done"; job: string; status?: string }
  | { type: "done"; reply: string; thread_id: string }
  | {
      type: "compaction";
      trigger: string;
      messages_before: number;
      messages_after: number;
      summary_preview?: string;
    }
  | { type: "error"; message: string };

export type CompactThreadResult = {
  thread_id: string;
  compacted: boolean;
  trigger: string;
  messages_before: number;
  messages_after: number;
  summary_preview: string;
  summary: string;
  detail: string;
};

export type CompactionSummaryResponse = {
  thread_id: string;
  has_compaction: boolean;
  summary: string | null;
};

export async function login(userId: string, displayName?: string) {
  return api<{ user_id: string; display_name: string | null }>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ user_id: userId, display_name: displayName }),
  });
}

export async function listThreads(userId: string) {
  return api<Thread[]>("/api/threads", { userId });
}

export async function createThread(userId: string, title = "New chat") {
  return api<Thread>("/api/threads", {
    method: "POST",
    userId,
    body: JSON.stringify({ title }),
  });
}

export async function renameThread(userId: string, threadId: string, title: string) {
  return api<Thread>(`/api/threads/${encodeURIComponent(threadId)}`, {
    method: "PATCH",
    userId,
    body: JSON.stringify({ title }),
  });
}

export async function deleteThread(userId: string, threadId: string) {
  return api<void>(`/api/threads/${encodeURIComponent(threadId)}`, {
    method: "DELETE",
    userId,
  });
}

export async function fetchCompactionSummary(userId: string, threadId: string) {
  return api<CompactionSummaryResponse>(
    `/api/threads/${encodeURIComponent(threadId)}/compaction`,
    { userId }
  );
}

export async function compactThreadHistory(userId: string, threadId: string) {
  return api<CompactThreadResult>(`/api/threads/${encodeURIComponent(threadId)}/compact`, {
    method: "POST",
    userId,
  });
}

export async function getMessages(userId: string, threadId: string) {
  return api<{ messages: ChatMessage[] }>(`/api/threads/${encodeURIComponent(threadId)}/messages`, {
    userId,
  });
}

export async function sendChat(userId: string, threadId: string, message: string) {
  return api<{ reply: string }>(`/api/threads/${encodeURIComponent(threadId)}/chat`, {
    method: "POST",
    userId,
    body: JSON.stringify({ message }),
  });
}


/**
 * Process one SSE event block and pass its parsed event to the caller.
 *
 * The callback may be asynchronous, allowing the caller to finish
 * processing A2UI messages before the next event is handled.
 */
async function dispatchSsePart(
  part: string,
  onEvent: (event: StreamChatEvent) => void | Promise<void>,
): Promise<void> {
  const line = part
    .split("\n")
    .map((value) => value.trim())
    .find((value) => value.startsWith("data:"));

  if (!line) {
    return;
  }

  const payload = line.slice(5).trim();

  if (!payload) {
    return;
  }

  let event: StreamChatEvent;

  try {
    event = JSON.parse(payload) as StreamChatEvent;
  } catch {
    // Ignore malformed JSON events without stopping the stream.
    return;
  }

  // Await the callback so events are processed in their original order.
  await onEvent(event);
}


/**
 * Send a message and consume the backend's Server-Sent Events stream.
 *
 * Events are dispatched sequentially. This is important for A2UI because
 * a surface must be created before its later updates can be processed.
 */
export async function streamChat(
  userId: string,
  threadId: string,
  message: string,
  onEvent: (event: StreamChatEvent) => void | Promise<void>,
  signal?: AbortSignal,
): Promise<void> {
  const headers = new Headers({
    "Content-Type": "application/json",
  });

  headers.set("X-User-Id", userId);

  const res = await fetch(
    `/api/threads/${encodeURIComponent(threadId)}/chat/stream`,
    {
      method: "POST",
      headers,
      body: JSON.stringify({ message }),
      signal,
    },
  );

  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || res.statusText);
  }

  const reader = res.body?.getReader();

  if (!reader) {
    throw new Error("Streaming not supported by this browser.");
  }

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();

    if (done) {
      break;
    }

    // Decode the incoming bytes while preserving incomplete UTF-8 sequences.
    buffer += decoder.decode(value, { stream: true });

    // A blank line separates SSE events.
    const parts = buffer.split("\n\n");

    // Keep the final incomplete event for the next stream chunk.
    buffer = parts.pop() ?? "";

    for (const part of parts) {
      await dispatchSsePart(part, onEvent);
    }
  }

  // Flush any remaining bytes from the decoder.
  buffer += decoder.decode();

  // Process a final event that did not end with a blank line.
  if (buffer.trim()) {
    await dispatchSsePart(buffer, onEvent);
  }
}

export async function fetchMemory(userId: string) {
  return api<MemoryBucket>("/api/memory", { userId });
}