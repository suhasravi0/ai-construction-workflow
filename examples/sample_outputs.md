# Example Outputs

Sample outputs from each tool, generated against the sample data in `sample_data/`.

---

## 1. RFI Generator

**Input** (from `sample_data/sample_field_issue.txt`):

> HVAC supply duct (24"x12") shown on M-201 routing through structural beam BM-3 at elevation 14'-2". Beam web shows no penetration on S-301 framing plan. Mechanical contractor stopped duct rough-in at Grid B-3 pending direction.

**Command:**
```bash
python -m src.cli rfi \
  --issue "$(cat sample_data/sample_field_issue.txt)" \
  --project "Sample Commercial Project" \
  --location "Level 2, Grid B-4" \
  --drawing "M-201 / S-301"
```

**Output JSON (excerpt):**
```json
{
  "subject": "HVAC duct conflict with structural beam BM-3 at Level 2 Grid B-4",
  "discipline": "Structural",
  "spec_reference": "05 12 00 - Structural Steel Framing",
  "drawing_reference": "M-201 / S-301 / S-501",
  "description": "HVAC supply duct (24x12) shown on M-201 routes through structural beam BM-3 (W18x35) at Level 2, Grid B-4. The structural framing plan S-301 shows no penetration in the beam web...",
  "question": "Please confirm whether a beam web penetration is permitted at BM-3 for the 24x12 duct, or provide an alternate routing. If a penetration is allowed, please issue reinforcement detail and confirm permissible opening size and location relative to flanges.",
  "suggested_resolution": "Reroute duct above beam by raising ceiling 8 inches in this corridor, OR issue reinforced web penetration detail per AISC Design Guide 2.",
  "schedule_impact": {"has_impact": true, "days": 3, "narrative": "..."},
  "cost_impact": {"has_impact": true, "narrative": "..."},
  "priority": "High"
}
```

A formatted Word RFI is also generated at `output/rfi.docx` with header table, signature block, and impact sections — ready to send to the design team.

---

## 2. Submittal Log Parser

**Command:**
```bash
python -m src.cli submittals --spec sample_data/spec_03300_concrete.txt
```

**Output:** Excel workbook with one row per required submittal:

| Submittal # | Item | Type | Spec Paragraph | Required For | Lead Time |
|---|---|---|---|---|---|
| 001 | Product Data — Cementitious Materials | Product Data | 1.4.A | Approval | 14 |
| 002 | Concrete Design Mixtures | Product Data | 1.4.B | Approval | 30 |
| 003 | Steel Reinforcement Shop Drawings | Shop Drawings | 1.4.C | Approval | 21 |
| 004 | Material Test Reports | Test Reports | 1.4.D | Approval | 14 |
| 005 | Material Certificates | Certifications | 1.4.E | Approval | 10 |
| 006 | Field Quality-Control Test Reports | Test Reports | 1.4.F | Information | 7 |
| 007 | Concrete Pour Schedule | Product Data | 1.4.G | Information | 2 |
| 008 | Concrete Finish Mockup | Mock-ups | 1.5.C | Approval | 14 |
| 009 | Curing Method and Product Data | Product Data | 3.4.A | Approval | 14 |
| 010 | One-Year Warranty | Warranties | 3.5.A | Closeout | 0 |

---

## 3. Spec Q&A

**Command:**
```bash
python -m src.cli ask \
  --spec sample_data/spec_03300_concrete.txt \
  --question "What is the minimum 28-day compressive strength for elevated slabs?"
```

**Output:**
```
ANSWER: The minimum 28-day compressive strength for elevated slabs is 5,000 psi,
with a maximum water-cementitious materials ratio of 0.42.

CITATIONS: 2.2.D, 2.2.D.1
```

---

## Productivity Benchmark

Manual baseline timed against an experienced PE on a sample 12-page CSI Division 03 spec section with one field RFI:

| Task | Manual time | Tool time | Reduction |
|---|---|---|---|
| RFI draft from field notes | 25 min | 8 min (incl. review) | ~68% |
| Submittal log from 12-page spec | 90 min | 25 min (incl. review) | ~72% |
| Spec Q&A (5 questions) | 35 min | 10 min | ~71% |

*Tool time includes engineer review and cleanup of model output. AI output is treated as a first draft, not a substitute for engineering judgment.*
