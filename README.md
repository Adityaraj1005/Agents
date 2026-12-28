# AI Assistant with Tool Calling, RAG and MCP

A command-line AI assistant for company employees. It answers general questions, checks the time and weather, and answers policy questions from a local knowledge base.

> **Note:** "Zorvex Technologies" is a made-up company name used only as an example. To use your own company, replace the documents in `knowledge_base/` and change the name in `simple_ai_assistant.py` (system prompt) and `tools.py` (tool description), then delete `vector_store.json` so it is rebuilt.

## Features

- **Streaming replies**: the answer appears on screen as the model writes it. Press `Ctrl+C` to stop a reply.
- **Tool calling**: the model can ask the program to run a function, and can chain several calls (up to 5 rounds per question).
- **RAG (Retrieval-Augmented Generation)**: relevant text is searched in company documents and given to the model, which cites the source.
- **MCP (Model Context Protocol)**: some tools run in a separate server process.
- **Chat history**: chats are saved as JSON files and can be resumed.

## How it works

```
You type a question
        |
simple_ai_assistant.py  --->  model (with the list of tools)
        |                        |
        |        answer directly, or ask for a tool
        |                        |
     run_tool (router) <---------+
        |
        |-- time, user city        -> mcp_client.py -> mcp_servers/utilityServer.py
        |-- weather, knowledge base -> tools.py (rag.py does the search)
        |
The tool result goes back to the model, which writes the final answer
```

### RAG in short

1. Each `.txt` file in `knowledge_base/` is split into chunks at blank lines.
2. Each chunk is turned into an embedding (a list of numbers that represents its meaning).
3. These are saved in `knowledge_base/vector_store.json`.
4. Your search query is also turned into an embedding.
5. The 2 most similar chunks (by cosine similarity) are sent to the model.

## Project structure

| Path | Purpose |
|---|---|
| `simple_ai_assistant.py` | Main program: chat loop, streaming, tool routing |
| `tools.py` | Local tools and their descriptions for the model |
| `rag.py` | Chunking, embeddings and search |
| `memory.py` | Save, load and list chats |
| `mcp_client.py` | Starts the MCP server and calls its tools |
| `mcp_servers/utilityServer.py` | MCP server for time and user city (used by the app) |
| `mcp_servers/weatherServer.py` | MCP weather server (not connected to the app yet) |
| `mcp_servers/knowledgeBase/` | MCP knowledge base server (not connected to the app yet) |
| `Utilities/utilities.py` | Debug logging |
| `knowledge_base/` | Sample company documents and the saved embeddings |
| `chat_history/` | Saved chats |
| `Code_Snippets/` | Small experiments made while learning |
| `chromadbStorage/` | Data from the ChromaDB experiment (not used by the app) |

## Setup

You need Python 3 and access to an OpenAI-compatible API that supports chat with tool calling, and embeddings.

```bash
git clone https://github.com/Adityaraj1005/Agents.git
cd Agents
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install openai python-dotenv numpy requests fastmcp
```

For the ChromaDB experiment, also run `pip install chromadb`.

Create a `.env` file in the project root:

```env
BASE_URL=your_api_base_url
API_KEY=your_api_key
MODEL=your_chat_model
EMBED_MODEL=your_embedding_model
KB_FOLDER=knowledge_base
VECTOR_STORE_FILE=knowledge_base/vector_store.json
CHAT_FOLDER=chat_history
DEBUG=False
```

Set `DEBUG=True` to see which tools are being called.

## Run

Run this from the project root:

```bash
python simple_ai_assistant.py
```

## Commands

| Command | Action |
|---|---|
| `/new` | Start a new chat |
| `/chats` | List saved chats |
| `/resume` | Pick an old chat to continue |
| `exit`, `quit`, `bye`, `goodbye` | Close the program |

## Example questions

- What is the weather in my city?
- How many days of maternity leave do we get?
- When are production deployments allowed?

## Note on the knowledge base

The embeddings are built only if `vector_store.json` does not exist. After editing the documents or changing `EMBED_MODEL`, delete that file and run the program again.

## Known limitations

- The user's city is hardcoded as Bangalore.
- Time and user city tools are defined both locally and on the MCP server, so the model receives them twice. The MCP version is the one that runs.
- A broken chat file causes an error instead of being skipped.

## File-by-file guide

### `Utilities/utilities.py`

Prints debug messages in grey, only when `DEBUG=True` is set in `.env`.

- `START_SEQUENCE` and `END_SEQUENCE` are terminal codes that turn grey text on and off.
- `log(text)` prints the message if debugging is on, and does nothing otherwise.
- Used by `simple_ai_assistant.py`, `tools.py` and `mcp_client.py` to show which tools run.