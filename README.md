# Create Essay Writer Agent

Multi-agent essay workflow powered by [LangGraph](https://github.com/langchain-ai/langgraph).  
The graph coordinates specialised agents for planning, research, drafting, and reflection / research critique.

## Features

- **Planner agent** – builds a structured outline keyed to the requested length.
- **Research agent** – queries Tavily (when `TAVILY_API_KEY` is configured) or generates offline context notes.
- **Generation agent** – turns the outline + research into an essay draft.
- **Reflection / critique agent** – reviews the draft and highlights research gaps with actionable revision notes.
- **CLI** – run the entire workflow from the terminal and optionally export the full LangGraph state.

## Getting Started

```bash
python -m venv .venv
.venv\Scripts\activate  # PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set the necessary API keys (OpenAI + optional Tavily) in your environment:

```powershell
$env:OPENAI_API_KEY = "sk-..."
$env:TAVILY_API_KEY = "tvly-..."  # optional
```

## Usage

### CLI

```bash
python main.py "Impacts of urban green spaces" --words 900 --notes "focus on public health"
```

Add `--export-json output/state.json` to capture the completed outline, research notes, draft, and critique for downstream tooling.

### Streamlit UI

```bash
streamlit run app.py
```

Enter a topic/title, optional notes, and click **Generate essay**. The interface displays each agent’s output and provides **Download DOCX** and **Download PDF** buttons.

## Project Structure

- `main.py` – Typer CLI launcher.
- `essay_agent/config.py` – shared config + `.env` loading.
- `essay_agent/state.py` – LangGraph state definition.
- `essay_agent/graph.py` – node logic and graph wiring.
- `essay_agent/workflow.py` – helper to run the graph.
- `essay_agent/exporters.py` – DOCX/PDF generators.
- `app.py` – Streamlit UI for interactive use.
- `requirements.txt` – Python dependencies.

## Next Steps

- Swap `ChatOpenAI` with any LangChain-compatible LLM.
- Extend the graph with an additional revision node that applies the critique automatically.
- Plug in domain-specific tools (local RAG, academic databases, etc.) inside `research_node`.

