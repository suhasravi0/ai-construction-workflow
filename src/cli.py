"""
CLI for the AI Construction Workflow toolkit.

Usage:
    python -m src.cli rfi --issue "..." --location "Grid B-4"
    python -m src.cli submittals --spec sample_data/spec_03300_concrete.txt
    python -m src.cli ask --spec sample_data/spec_03300_concrete.txt --question "..."
"""
import json
from pathlib import Path

import click

from .rfi_generator import generate_rfi, render_rfi_docx
from .submittal_parser import parse_submittals, render_submittal_log_xlsx
from .spec_qa import ask_spec


@click.group()
def cli():
    """AI-assisted construction document automation."""
    pass


@cli.command()
@click.option("--issue", required=True, help="Field issue description.")
@click.option("--project", default="Sample Commercial Project", help="Project name.")
@click.option("--location", default="", help="Location on site (grid line, room, etc.).")
@click.option("--drawing", default="", help="Drawing or sheet reference.")
@click.option("--out", default="output/rfi.docx", help="Output Word file path.")
def rfi(issue, project, location, drawing, out):
    """Draft an RFI from a field issue description."""
    click.echo("Drafting RFI...")
    rfi_data = generate_rfi(
        issue_description=issue,
        project_name=project,
        location=location,
        drawing_ref=drawing,
    )
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    render_rfi_docx(rfi_data, out_path)
    json_path = out_path.with_suffix(".json")
    json_path.write_text(json.dumps(rfi_data, indent=2))
    click.echo(f"RFI written to {out_path}")
    click.echo(f"Structured JSON: {json_path}")


@cli.command()
@click.option("--spec", required=True, type=click.Path(exists=True), help="Path to spec section text file.")
@click.option("--out", default="output/submittal_log.xlsx", help="Output Excel file path.")
def submittals(spec, out):
    """Extract a submittal log from a spec section."""
    click.echo(f"Parsing submittals from {spec}...")
    spec_text = Path(spec).read_text()
    log = parse_submittals(spec_text)
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    render_submittal_log_xlsx(log, out_path)
    json_path = out_path.with_suffix(".json")
    json_path.write_text(json.dumps(log, indent=2))
    click.echo(f"Found {len(log.get('submittals', []))} submittals.")
    click.echo(f"Submittal log written to {out_path}")
    click.echo(f"Structured JSON: {json_path}")


@cli.command()
@click.option("--spec", required=True, type=click.Path(exists=True), help="Path to spec section.")
@click.option("--question", required=True, help="Question to ask.")
def ask(spec, question):
    """Ask a question about a specification document."""
    spec_text = Path(spec).read_text()
    answer = ask_spec(spec_text, question)
    click.echo("")
    click.echo(answer)


if __name__ == "__main__":
    cli()
