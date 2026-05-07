"""
RFI Generator
-------------
Converts field issue descriptions into formatted RFI documents using
the Anthropic API. Outputs both structured JSON and a Word document.
"""
import json
import os
from datetime import datetime
from pathlib import Path

from anthropic import Anthropic
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from .prompts import RFI_SYSTEM_PROMPT


def generate_rfi(
    issue_description: str,
    project_name: str = "[Project Name]",
    location: str = "",
    drawing_ref: str = "",
    contractor: str = "[Contractor]",
    architect: str = "[Architect of Record]",
    model: str = "claude-sonnet-4-5",
) -> dict:
    """
    Generate a structured RFI from a free-text field issue description.

    Returns the parsed JSON dict from the model. Raises if the model
    returns invalid JSON.
    """
    client = Anthropic()

    user_message = (
        f"Project: {project_name}\n"
        f"Location on site: {location or 'Not specified'}\n"
        f"Drawing reference (if known): {drawing_ref or 'Not specified'}\n\n"
        f"Field issue:\n{issue_description}\n\n"
        f"Draft the RFI."
    )

    response = client.messages.create(
        model=model,
        max_tokens=2000,
        system=RFI_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()
    # Strip markdown fences if the model adds them despite instructions
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    rfi = json.loads(raw)
    rfi["_meta"] = {
        "project": project_name,
        "contractor": contractor,
        "architect": architect,
        "date_issued": datetime.today().strftime("%Y-%m-%d"),
    }
    return rfi


def render_rfi_docx(rfi: dict, output_path: str | Path) -> Path:
    """Render an RFI dict as a formatted Word document."""
    output_path = Path(output_path)
    doc = Document()

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("REQUEST FOR INFORMATION")
    title_run.bold = True
    title_run.font.size = Pt(16)

    # Header table
    meta = rfi.get("_meta", {})
    header = doc.add_table(rows=4, cols=4)
    header.style = "Light Grid Accent 1"
    cells = header.rows[0].cells
    cells[0].text = "RFI No."
    cells[1].text = rfi.get("rfi_number", "TBD")
    cells[2].text = "Date"
    cells[3].text = meta.get("date_issued", "")

    cells = header.rows[1].cells
    cells[0].text = "Project"
    cells[1].text = meta.get("project", "")
    cells[2].text = "Priority"
    cells[3].text = rfi.get("priority", "Medium")

    cells = header.rows[2].cells
    cells[0].text = "From"
    cells[1].text = meta.get("contractor", "")
    cells[2].text = "To"
    cells[3].text = meta.get("architect", "")

    cells = header.rows[3].cells
    cells[0].text = "Discipline"
    cells[1].text = rfi.get("discipline", "")
    cells[2].text = "Spec Ref"
    cells[3].text = rfi.get("spec_reference", "N/A")

    doc.add_paragraph()

    # Subject
    subj = doc.add_paragraph()
    subj.add_run("Subject: ").bold = True
    subj.add_run(rfi.get("subject", ""))

    drawing = doc.add_paragraph()
    drawing.add_run("Drawing Reference: ").bold = True
    drawing.add_run(rfi.get("drawing_reference", "N/A"))

    # Body sections
    def add_section(heading: str, body: str):
        h = doc.add_paragraph()
        h_run = h.add_run(heading)
        h_run.bold = True
        h_run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        doc.add_paragraph(body)

    add_section("DESCRIPTION", rfi.get("description", ""))
    add_section("QUESTION", rfi.get("question", ""))
    add_section("SUGGESTED RESOLUTION", rfi.get("suggested_resolution", ""))

    # Impact
    sched = rfi.get("schedule_impact", {})
    cost = rfi.get("cost_impact", {})
    sched_text = (
        f"{'Yes — ' + str(sched.get('days', 0)) + ' days. ' if sched.get('has_impact') else 'No. '}"
        f"{sched.get('narrative', '')}"
    )
    cost_text = (
        f"{'Yes. ' if cost.get('has_impact') else 'No. '}"
        f"{cost.get('narrative', '')}"
    )
    add_section("SCHEDULE IMPACT", sched_text)
    add_section("COST IMPACT", cost_text)

    # Signature block
    doc.add_paragraph()
    sig = doc.add_table(rows=2, cols=2)
    sig.rows[0].cells[0].text = "Submitted by:"
    sig.rows[0].cells[1].text = "Response by:"
    sig.rows[1].cells[0].text = "________________________\nDate:"
    sig.rows[1].cells[1].text = "________________________\nDate:"

    doc.save(output_path)
    return output_path
