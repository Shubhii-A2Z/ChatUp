| `type` | Example `data: {...}` | Meaning |
| --- | --- | --- |
| `start` | `data: {"type":"start"}` | Stream/turn started. |
| `token_start` | `data: {"type":"token_start"}` | Assistant is about to stream text tokens. |
| `token` | `data: {"type":"token","content":"Hello"}` | A chunk of the assistant's reply text. |
| `status` | `data: {"type":"status","message":"Thinking..."}` | Progress/status message shown in the activity panel. |
| `tool_call` | `data: {"type":"tool_call","name":"search_memory","args_summary":"query=..."}` | Agent invoked a tool (`args_summary` is optional). |
| `tool_result` | `data: {"type":"tool_result","name":"search_memory","preview":"3 items"}` | Tool returned a result (`preview` is optional). |
| `e2b_status` | `data: {"type":"e2b_status","enabled":true,"message":"Sandbox ready"}` | E2B sandbox availability/status. |
| `job_started` | `data: {"type":"job_started","job":"memory_extraction"}` | Background job started. |
| `job_done` | `data: {"type":"job_done","job":"memory_extraction","status":"ok"}` | Background job finished (`status` is optional). |
| `compaction` | `data: {"type":"compaction","trigger":"auto","messages_before":40,"messages_after":12,"summary_preview":"..."}` | Thread history was compacted (`summary_preview` is optional). |
| `done` | `data: {"type":"done","reply":"Full reply text","thread_id":"user:main"}` | Final event with the complete reply and `thread_id`. |
| `error` | `data: {"type":"error","message":"Something went wrong"}` | Error occurred during streaming. |