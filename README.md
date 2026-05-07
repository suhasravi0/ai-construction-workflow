# AI-Assisted Construction Workflow Automation

A Python toolkit that uses generative AI to automate three of the most paperwork-heavy, time-bleeding tasks in commercial construction project administration:

1. **RFI drafting** — Convert a field issue into a properly formatted Request for Information with discipline, spec reference, suggested resolution, and schedule/cost impact assessment.
2. **Submittal log generation** — Parse a CSI MasterFormat spec section and extract every required submittal into a structured Excel log.
3. **Spec Q&A** — Ask natural-language questions about a specification document and get cited answers in seconds.

Built for project engineers, APMs, and field staff who spend 30–60% of their week reading spec sections and drafting documents.

---

## Why this exists

On a typical mid-size commercial job, a project engineer drafts 50–200 RFIs and manages a submittal log of 300–800 line items per spec division. Most of that work is pattern application — the same fields, the same CSI lookups, the same cross-references — done by hand because no off-the-shelf tool understands construction context.

This project shows how a small, focused GenAI integration can compress that workflow without giving up engineering control: every output is structured, citation-backed, and treated as a first draft for engineer review.

**Productivity benchmark on sample data: 68–72% reduction in time-to-first-draft.** See [`examples/sample_outputs.md`](examples/sample_outputs.md).

---

## Architecture

```
┌─────────────────────┐
│  CLI (src/cli.py)   │
└──────────┬──────────┘
           │
   ┌───────┼────────────────┐
   ▼       ▼                ▼
┌────────┐ ┌─────────────┐ ┌──────────┐
│  RFI   │ │  Submittal  │ │ Spec Q&A │
│  Gen   │ │   Parser    │ │          │
└───┬────┘ └──────┬──────┘ └─────┬────┘
    │             │              │
    └─────────────┼──────────────┘
                  ▼
        ┌──────────────────┐
        │ Anthropic Claude │
        │  (Sonnet 4.5)    │
        └──────────────────┘
                  │
    ┌─────────────┼──────────────┐
    ▼             ▼              ▼
 .docx RFI    .xlsx Log     Cited Answer
```

Each module sends a domain-specific system prompt that enforces JSON output. The CLI orchestrates the call and renders structured results into industry-standard formats (Word RFI, Excel submittal log) using `python-docx` and `openpyxl`.

---

## Install

```bash
git clone https://github.com/<your-username>/ai-construction-workflow.git
cd ai-construction-workflow
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and paste your ANTHROPIC_API_KEY
```

Get an API key at https://console.anthropic.com/.

---

## Usage

### Draft an RFI

```bash
python -m src.cli rfi \
  --issue "HVAC duct conflicts with structural beam BM-3 at Grid B-4. Beam web shows no penetration on S-301." \
  --project "Sample Commercial Project" \
  --location "Level 2, Grid B-4" \
  --drawing "M-201 / S-301"
```

Outputs `output/rfi.docx` (formatted Word RFI) and `output/rfi.json` (structured data for ingestion into Procore, Newforma, or any RFI system).

### Generate a submittal log from a spec section

```bash
python -m src.cli submittals --spec sample_data/spec_03300_concrete.txt
```

Outputs `output/submittal_log.xlsx` with one row per required submittal, including type, spec paragraph reference, lead time estimate, and approval/information/closeout classification.

### Ask a question about a spec

```bash
python -m src.cli ask \
  --spec sample_data/spec_03300_concrete.txt \
  --question "What is the testing frequency for compressive strength?"
```

Returns a cited answer pointing to the exact paragraph in the spec.

---

## Project structure

```
ai-construction-workflow/
├── README.md
├── requirements.txt
├── .env.example
├── src/
│   ├── __init__.py
│   ├── prompts.py             # System prompts for each task
│   ├── rfi_generator.py       # RFI generation + .docx renderer
│   ├── submittal_parser.py    # Submittal extraction + .xlsx renderer
│   ├── spec_qa.py             # Spec Q&A
│   └── cli.py                 # Click-based CLI
├── sample_data/
│   ├── spec_03300_concrete.txt    # CSI Division 03 spec excerpt
│   └── sample_field_issue.txt     # Field issue for RFI demo
└── examples/
    └── sample_outputs.md      # Example outputs and benchmark
```

---

## Design notes

**Why structured JSON output?** Industry RFI/submittal systems (Procore, Newforma, Aconex, Asite) expect tabular data, not prose. Forcing the model to return JSON makes outputs immediately ingestible.

**Why cite paragraph references?** A spec answer without a citation is a liability. The Q&A module is constrained by prompt to refuse uncited claims and to flag when the spec does not address a question.

**Why keep the engineer in the loop?** Construction documents drive contracts and money. Every output here is a first draft — designed to save typing, not to replace review. The benchmark in `examples/sample_outputs.md` includes engineer review time.

---

## Roadmap

- [ ] Procore API write-back (post RFIs directly to project)
- [ ] PDF spec ingestion (auto-extract text from drawings/specs)
- [ ] Multi-section submittal log consolidation across full spec book
- [ ] Change order narrative generator
- [ ] Daily report summarization from raw field notes

---

## Tech stack

- **Python 3.11+**
- **Anthropic Claude (Sonnet 4.5)** — structured output, long-context spec parsing
- **python-docx** — Word RFI rendering
- **openpyxl** — Excel submittal log rendering
- **Click** — CLI

---

## Author

**Suhas Ravi, CMIT, LEED GA**
MS Construction Management — University of Texas at Arlington
[LinkedIn](https://www.linkedin.com/in/suhasravi0)

---

## License

MIT
