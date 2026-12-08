# 🤖 ChatUpAI

### An AI agent that remembers, executes, and interacts.

ChatUpAI is a stateful AI agent built to go beyond traditional chatbots. It combines **long-term memory, intelligent context management, real-time streaming, isolated code execution, and generative UI** to create a more capable conversational experience.

Instead of treating every conversation as a fresh interaction, ChatUpAI can retain useful information, manage long conversations, execute tasks through tools, and present responses through interactive interfaces.

---

## 🎬 Project Demo

🎥 **[Watch ChatUpAI in action](YOUR_DEMO_VIDEO_URL)**

---

## 🛠️ Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=flat-square)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Temporal](https://img.shields.io/badge/Temporal-000000?style=flat-square)
![LangSmith](https://img.shields.io/badge/LangSmith-6E40C9?style=flat-square)
![E2B](https://img.shields.io/badge/E2B-Sandbox-orange?style=flat-square)

---

## ✨ Features at a Glance

| Feature | Description |
|---|---|
| 🧠 Long-Term Memory | Remembers useful information across conversations |
| 📝 Context Compaction | Summarizes older messages while preserving recent context |
| ⚡ Real-Time Streaming | Streams responses using Server-Sent Events |
| 🧑‍💻 Code Execution | Runs code and commands inside an isolated E2B environment |
| 🎨 Generative UI | Generates interactive responses using Google A2UI |
| 🔍 Observability | Tracks model calls and agent execution with LangSmith |
| ⏳ Background Workflows | Uses Temporal for durable asynchronous processing |

---

## 📸 Explore ChatUpAI

### 💬 Conversational Interface

<img width="1902" height="891" src="https://github.com/user-attachments/assets/4b7135c9-8e42-4d79-ab40-c58d13730a22" />

### 🧠 Long-Term Memory Dashboard

<!-- Replace the URL below with your GitHub memory screenshot attachment URL -->
<img width="907" height="617" src="https://github.com/user-attachments/assets/2473d4f4-7374-4c89-98b3-d78f6fde51f6" />

### 🔍 LangSmith Tracing

<!-- Replace the URL below with your GitHub LangSmith screenshot attachment URL -->

<img width="1778" height="836" src="https://github.com/user-attachments/assets/9be7cbaa-74da-4e29-afb8-1912547a5b92" />

---

## 🧠 Memory That Persists

One of ChatUpAI's core features is its multi-layered memory system.

The agent maintains different categories of long-term memory, each serving a distinct purpose.

| Memory Type | Purpose |
|---|---|
| 📚 Semantic Memory | Stores useful facts and knowledge learned across conversations |
| 📖 Episodic Memory | Retains important events and experiences from previous interactions |
| ⚙️ Procedural Memory | Stores instructions, preferences, and ways of performing tasks |
| 👤 User Profile | Maintains user-specific information and preferences |

### How Memory Works

- Memories can be created automatically by the agent.
- Users can explicitly trigger memory operations.
- Memories are persisted for future conversations.
- Users can view their stored memories through the application interface.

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

### Context Compaction Flow

```text
Original Conversation
        |
        v
Threshold Reached
        |
        v
Summarize Older Messages
        |
        v
Compact Conversation History
        |
        +-- Summary of Older Messages
        |
        +-- Latest Messages Preserved
                    |
                    v
           Continue Conversation
```

The objective is to maintain conversational continuity while reducing the amount of historical context passed to subsequent model calls.

---

## ⚡ Real-Time Streaming

ChatUpAI supports incremental response delivery using **Server-Sent Events (SSE)**.

Instead of waiting for the complete response, the frontend receives generated output as it becomes available.

```text
Frontend
   |
   | HTTP Request
   v
Python Backend
   |
   v
LangGraph Agent
   |
   | Generated Output
   v
SSE Response Stream
   |
   v
Frontend UI
```

This creates a more responsive experience and supports real-time interaction with the agent.

---

## 🧑‍💻 An Agent That Can Execute Tasks

ChatUpAI integrates [E2B](https://e2b.dev/) to provide the agent with an isolated execution environment.

Through tool calling, the agent can interact with the sandbox to perform computational and file-based tasks.

| Tool Capability | Description |
|---|---|
| Execute Code | Run Python code inside the sandbox |
| Run Commands | Execute shell commands |
| Write Files | Create and modify files |
| Read Files | Inspect file contents |
| List Files | Explore files and directories |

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

## 💡 Engineering Highlights

ChatUpAI explores several important challenges in building AI agent applications:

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

---

### ChatUpAI — Remember. Execute. Interact.
