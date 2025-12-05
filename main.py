"""CLI entry point for LangGraph Agent Essay Writer"""
import json
import sys
from typing import Optional
from pathlib import Path
from agent_essay.workflow import run_workflow
import typer
app = typer.Typer(help="Compose essays via a multi-agent LangGraph workflow.")

@app.command()
def run(
    topic:str = typer.Argument("topic",help="Essay topic or question prompt."),
    words_note: int = typer.Option(600, "--words", "-w", help="Approximate word count target."),
    revision_max:int = typer.Option(3, "--revision-max", help="Max revision number."),
    notes: Optional[str] =typer.Option(None, "--notes", "-n", help="Additional instructions (e.g., tone, audience, citations)."),
    export_json:Optional[Path]=typer.Option(None, "--export-json", "-j", help="Optional path to save the full state (outline, research, draft, critique)."),
):
    result = run_workflow(topic, words_note,revision_max , notes)
    typer.echo(f"Running {topic}")
    typer.echo(f"Result: {result}")
    if export_json:
        export_json.write_text(json.dumps(result, indent=2))
        typer.echo(f"\nState exported to {export_json}")


if __name__ == "__main__":
    app()
