# 🤖 ChatUpAI

### An AI agent that remembers, executes, and interacts.

ChatUpAI is a stateful AI agent built to go beyond traditional chatbots. It combines **long-term memory, intelligent context management, real-time streaming, isolated code execution, and generative UI** to create a more capable conversational experience.

Instead of treating every conversation as a fresh interaction, ChatUpAI can retain useful information, manage long conversations, execute tasks through tools, and present responses through interactive interfaces.

\<p align="center">   \<a href="YOUR_DEMO_VIDEO_URL">     \<img src="docs/images/chatupai-demo-thumbnail.png" alt="Watch the ChatUpAI demo" width="80%">   \</a>   \<br>   \<b>▶ Watch the ChatUpAI Demo\</b> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-Backend-blue?logo=python](https://img.shields.io/badge/Python-Backend-blue?logo=python)" alt="Python">   \<img src="[https://img.shields.io/badge/LangChain-Agent%20Framework-green](https://img.shields.io/badge/LangChain-Agent%20Framework-green)" alt="LangChain">   \<img src="[https://img.shields.io/badge/LangGraph-Agent%20Orchestration-orange](https://img.shields.io/badge/LangGraph-Agent%20Orchestration-orange)" alt="LangGraph">   \<img src="[https://img.shields.io/badge/PostgreSQL-Database-blue?logo=postgresql](https://img.shields.io/badge/PostgreSQL-Database-blue?logo=postgresql)" alt="PostgreSQL">   \<img src="[https://img.shields.io/badge/LangSmith-Observability-purple](https://img.shields.io/badge/LangSmith-Observability-purple)" alt="LangSmith"> \</p>

---

## ✨ What makes ChatUpAI different?

| Feature                | What it does                                              |
| ---------------------- | --------------------------------------------------------- |
| 🧠 Long-Term Memory    | Remembers useful information across conversations         |
| 📝 Context Compaction  | Summarizes older messages while preserving recent context |
| ⚡ Real-Time Streaming  | Streams responses to the frontend using SSE               |
| 🧑‍💻 Code Execution   | Runs code and commands inside an isolated E2B environment |
| 🎨 Generative UI       | Generates interactive UI responses using Google A2UI      |
| 🔍 Observability       | Tracks model calls and agent execution with LangSmith     |
| ⏳ Background Workflows | Uses Temporal for durable asynchronous processing         |

---

## 📸 Explore the Application

\<details open>
\<summary>\<b>💬 Conversational Interface\</b>\</summary>

\<br>



A conversational interface designed for interacting with a stateful AI agent, with real-time streaming and tool-assisted responses.

\</details>

\<details>
\<summary>\<b>🧠 Long-Term Memory Dashboard\</b>\</summary>

\<br>



Users can inspect the different types of memories maintained by the agent, including semantic, episodic, procedural, and profile-based information.

\</details>

\<details>
\<summary>\<b>🔍 LangSmith Tracing & Observability\</b>\</summary>

\<br>



Inspect model calls, agent execution, and tool interactions through LangSmith traces.

\</details>

---

## 🧠 Memory That Persists

One of ChatUpAI's core features is its multi-layered memory system.

The agent maintains different categories of long-term memory, each serving a distinct purpose.

\<table>
&#x20; \<tr>
&#x20;   \<td width="50%">
&#x20;     \<h3>📚 Semantic Memory\</h3>
&#x20;     Stores useful facts, knowledge, and information learned across conversations.
&#x20;   \</td>
&#x20;   \<td width="50%">
&#x20;     \<h3>📖 Episodic Memory\</h3>
&#x20;     Retains important events, experiences, and past interactions.
&#x20;   \</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td width="50%">
&#x20;     \<h3>⚙️ Procedural Memory\</h3>
&#x20;     Stores instructions, preferences, and ways of performing tasks.
&#x20;   \</td>
&#x20;   \<td width="50%">
&#x20;     \<h3>👤 User Profile\</h3>
&#x20;     Maintains user-specific information and preferences.
&#x20;   \</td>
&#x20; \</tr>
\</table>

### How memory works

- Memories can be created automatically by the agent.
- Users can explicitly trigger memory operations.
- Memories are persisted for future conversations.
- Users can view their memories through the application interface.

This allows ChatUpAI to build continuity across conversations while making its memory system visible to the user.

---

## 📝 Smarter Context Management

Long conversations can become expensive and eventually exceed an LLM's context window.

ChatUpAI uses **LangChain summarization middleware** to compact conversation history while retaining useful context.

### Automatic Compaction

When configured message or token thresholds are reached, the middleware can automatically summarize older conversation history.

### Manual Compaction

Users can explicitly trigger context compaction for a thread whenever needed.

The compaction process preserves the latest messages while replacing older conversational history with a more compact summary.

\<details>
\<summary>\<b>How context compaction works\</b>\</summary>

\<br>

```text
Original Conversation
        │
        ▼
Threshold Reached
        │
        ▼
Summarize Older Messages
        │
        ▼
Compact Conversation History
        │
        ├── Summary of Older Messages
        │
        └── Latest Messages Preserved
                    │
                    ▼
           Continue Conversation
```

The objective is to maintain conversational continuity while reducing the amount of historical context passed to subsequent model calls.

\</details>

---

## ⚡ Real-Time Streaming

ChatUpAI supports incremental response delivery using **Server-Sent Events (SSE)**.

Instead of waiting for the complete response, the frontend receives generated output as it becomes available.

```text
Frontend
   │
   │  HTTP Request
   ▼
Python Backend
   │
   ▼
LangGraph Agent
   │
   │  Generated Tokens / Events
   ▼
SSE Response Stream
   │
   ▼
Frontend UI
```

This creates a more responsive experience and supports real-time interaction with the agent.

---

## 🧑‍💻 An Agent That Can Execute Tasks

ChatUpAI integrates [E2B](https://e2b.dev/) to provide the agent with an isolated execution environment.

Through tool calling, the agent can interact with the sandbox to perform computational and file-based tasks.

| Tool Capability | Description                        |
| --------------- | ---------------------------------- |
| Execute Code    | Run Python code inside the sandbox |
| Run Commands    | Execute shell commands             |
| Write Files     | Create and modify files            |
| Read Files      | Inspect file contents              |
| List Files      | Explore files and directories      |

The execution environment is isolated from the main application runtime, allowing the agent to perform tasks in a controlled environment.

---

## 🎨 Generative UI with Google A2UI

Why should every AI response be plain text?

ChatUpAI integrates **Google A2UI** to support agent-generated interactive interfaces.

When an interactive presentation is more useful than a conventional text response, the agent can generate structured UI components for the frontend to render.

This enables richer responses with interactive elements instead of relying exclusively on Markdown or plain text.

The agent can choose between text-based responses and interactive UI depending on the task.

---

## 🔍 Observability with LangSmith

Building an agent involves more than a single model call.

ChatUpAI uses [LangSmith](https://smith.langchain.com/) to track and inspect model interactions and agent execution.

\<p align="center">
&#x20; \<img src="docs/images/chatupai-langsmith.png" alt="LangSmith traces for ChatUpAI" width="90%">
\</p>

With LangSmith, the execution flow can be inspected to understand:

- LLM calls and generated responses.
- Agent execution traces.
- Tool-calling interactions.
- Model behavior during multi-step workflows.
- Debugging and analysis of agent execution.

Observability makes it easier to understand what happens inside the agent instead of treating it as a black box.

---

## 🏗️ System Architecture

ChatUpAI combines a stateful agent with persistent memory, context management, tool execution, and background workflows.

```mermaid
flowchart TD
    U["Frontend"] -->|"SSE"| API["Python Backend"]

    API --> AG["LangGraph Agent"]

    AG --> MEM["Long-Term Memory"]
    AG --> CTX["Context Management"]
    AG --> TOOL["Tool Calling"]
    AG --> UI["Google A2UI"]

    MEM --> DB[("PostgreSQL")]

    CTX --> SUM["Summarization Middleware"]

    TOOL --> E2B["E2B Sandbox"]

    AG --> LS["LangSmith Tracing"]

    AG -->|"Streaming Output"| API
    API --> U

    TEMP["Temporal"] --> BG["Background Workflows"]
    BG --> DB
```

### Agent Execution Flow

1. The frontend sends a request to the Python backend.
2. The LangGraph agent processes the conversation.
3. Relevant memories and conversational context are used.
4. The agent can invoke tools when required.
5. The agent generates a text or interactive UI response.
6. The response is streamed back to the frontend.

---

## 🛠️ Tech Stack

\<table>
&#x20; \<tr>
&#x20;   \<th>Technology\</th>
&#x20;   \<th>Role\</th>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>Python\</b>\</td>
&#x20;   \<td>Backend application\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>LangChain\</b>\</td>
&#x20;   \<td>LLM integration, tools, and middleware\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>LangGraph\</b>\</td>
&#x20;   \<td>Stateful agent orchestration\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>Temporal\</b>\</td>
&#x20;   \<td>Durable background workflow orchestration\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>LangSmith\</b>\</td>
&#x20;   \<td>LLM tracing and observability\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>PostgreSQL\</b>\</td>
&#x20;   \<td>Persistent application and memory storage\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>E2B\</b>\</td>
&#x20;   \<td>Isolated code and command execution\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>Server-Sent Events\</b>\</td>
&#x20;   \<td>Real-time response streaming\</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td>\<b>Google A2UI\</b>\</td>
&#x20;   \<td>Agent-generated interactive UI\</td>
&#x20; \</tr>
\</table>

---

## 💡 Engineering Highlights

ChatUpAI explores several important challenges in building production-oriented AI agent applications:

- **Stateful Agent Design:** Maintaining meaningful state across conversations.
- **Memory Architecture:** Separating semantic, episodic, procedural, and profile memories.
- **Context Window Management:** Summarizing and compacting older messages while preserving recent context.
- **Streaming Architecture:** Delivering incremental model output through SSE.
- **Tool Integration:** Connecting the agent to an isolated execution environment.
- **Generative UI:** Transforming agent responses into structured interactive interfaces.
- **Observability:** Tracking model calls and multi-step agent execution.
- **Asynchronous Workflows:** Using Temporal for durable background processing.

---

## 🚀 Getting Started

### Prerequisites

Make sure you have the following installed or configured:

- Python
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL
- E2B API key
- LangSmith API key
- LLM provider API key

### Installation

```bash
# Clone the repository
git clone YOUR_REPOSITORY_URL

# Navigate into the project
cd ChatUpAI

# Install dependencies
uv sync
```

### Environment Configuration

Create a `.env` file and configure the required environment variables.

```env
DATABASE_URL=your_postgresql_connection_string

LLM_API_KEY=your_llm_api_key

E2B_API_KEY=your_e2b_api_key

LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=ChatUpAI
```

> The exact environment variable names and additional configuration may vary depending on your project setup. Never commit API keys or secrets to version control.

### Run the Application

```bash
uv run uvicorn main:app --app-dir src --reload
```

The backend will start locally using Uvicorn.

---

## 🔮 What's Next?

Some areas for future exploration:

- More advanced memory retrieval and relevance ranking.
- Improved memory lifecycle and user controls.
- Additional agent tools and integrations.
- More interactive A2UI components.
- Further optimization of context compaction.
- Enhanced agent execution and workflow monitoring.

---

## 💬 Final Thoughts

ChatUpAI is an exploration of what happens when conversational AI is combined with persistent memory, context management, tool execution, and interactive interfaces.

The goal is to build an agent that doesn't just respond to messages, but can **remember relevant information, execute tasks, and interact with users in more meaningful ways.**

\<p align="center">
&#x20; \<b>ChatUpAI — Remember. Execute. Interact.\</b>
\</p>
