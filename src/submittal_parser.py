"""
Submittal Log Parser
--------------------
Parses CSI MasterFormat spec sections and extracts every required
submittal into a structured submittal log. Outputs JSON + Excel.
"""
import json
from pathlib import Path

from anthropic import Anthropic
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from .prompts import SUBMITTAL_SYSTEM_PROMPT


def parse_submittals(spec_text: str, model: str = "claude-sonnet-4-5") -> dict:
    """Extract submittals from a spec section. Returns parsed JSON dict."""
    client = Anthropic()
    response = client.messages.create(
        model=model,
        max_tokens=4000,
        system=SUBMITTAL_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": spec_text}],
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)


def render_submittal_log_xlsx(log: dict, output_path: str | Path) -> Path:
    """Render a submittal log as a formatted Excel file."""
    output_path = Path(output_path)
    wb = Workbook()
    ws = wb.active
    ws.title = "Submittal Log"

    # Title row
    ws["A1"] = f"Submittal Log — {log.get('spec_section', '')}"
    ws["A1"].font = Font(size=14, bold=True, color="1F4E79")
    ws.merge_cells("A1:H1")

    headers = [
        "Submittal #",
        "Item",
        "Type",
        "Spec Paragraph",
        "Description",
        "Required For",
        "Lead Time (days)",
        "Status",
    ]
    for col, h in enumerate(headers, start=1):
        cell = ws.cell(row=3, column=col, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = Alignment(horizontal="center", wrap_text=True)

    for i, item in enumerate(log.get("submittals", []), start=1):
        row = i + 3
        ws.cell(row=row, column=1, value=f"{i:03d}")
        ws.cell(row=row, column=2, value=item.get("item", ""))
        ws.cell(row=row, column=3, value=item.get("type", ""))
        ws.cell(row=row, column=4, value=item.get("spec_paragraph", ""))
        ws.cell(row=row, column=5, value=item.get("description", ""))
        ws.cell(row=row, column=6, value=item.get("required_for", ""))
        ws.cell(row=row, column=7, value=item.get("typical_lead_time_days", ""))
        ws.cell(row=row, column=8, value="Pending")

    widths = [12, 28, 18, 14, 45, 14, 16, 12]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[ws.cell(row=3, column=i).column_letter].width = w

    wb.save(output_path)
    return output_path
