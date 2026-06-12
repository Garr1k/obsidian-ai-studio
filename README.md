# Obsidian AI Studio

Obsidian AI Studio is a local Streamlit dashboard and Markdown workflow for turning the open-source [`Hands-On-AI-Engineering`](https://github.com/Sumanth077/Hands-On-AI-Engineering) collection into a practical AI/MVP research lab.

It helps you inspect AI-agent examples, launch selected modules, collect their outputs, structure reports with templates, and export everything into an Obsidian knowledge base.

## What it does

- Builds a catalog of projects from `Hands-On-AI-Engineering`.
- Shows a local Streamlit dashboard with filters, scores, categories, dependencies, API-key requirements, and README previews.
- Provides launch helpers for selected modules:
  - `startup_analyst`
  - `competitive_intelligence_agent`
  - `youtube_transcript_rag`
- Exports agent results into Obsidian-compatible Markdown.
- Provides reusable report templates:
  - `startup-analysis`
  - `competitor-battlecard`
  - `youtube-summary`
  - `research-brief`
  - `mvp-prd`
  - `technical-architecture`
- Automatically collects module outputs from `artifacts/<module_slug>/` and `.runtime/*.log`.
- Standardizes durable module outputs with `scripts/write_artifact.py` and `manifest.json`.

## Repository layout

```text
.
├── app.py                         # Streamlit dashboard
├── adapters/                      # Drop-in helper snippets for selected modules
├── artifacts/                     # Example module outputs and artifact docs
├── data/catalog.json              # Generated project catalog
├── scripts/
│   ├── setup_source_repo.py        # Clone upstream Hands-On-AI-Engineering locally
│   ├── build_catalog.py            # Build catalog from upstream project tree
│   ├── launch_module.py            # Launch selected modules
│   ├── write_artifact.py           # Write standardized module outputs
│   ├── collect_results.py          # List/show/export collected outputs
│   ├── export_report.py            # Export a report to Obsidian Markdown
│   └── export_obsidian_notes.py    # Generate starter Obsidian notes
├── src/
│   ├── artifact_writer.py
│   ├── module_registry.py
│   ├── obsidian_exporter.py
│   ├── report_templates.py
│   └── result_collector.py
├── templates/                     # Markdown report templates
└── tests/                         # Pytest suite
```

The upstream source repository is intentionally **not vendored into Git**. Clone it locally when needed:

```bash
python scripts/setup_source_repo.py
```

That creates:

```text
vendor/Hands-On-AI-Engineering/
```

## Quick start

### Windows cmd

```cmd
cd /d H:\AI_LAB\Obsidian-AI-Studio
uv run --with streamlit streamlit run app.py --server.headless true
```

Open:

```text
http://localhost:8501
```

### Git Bash / MSYS

```bash
cd /h/AI_LAB/Obsidian-AI-Studio
uv run --with streamlit streamlit run app.py --server.headless true
```

## Fresh clone setup

```bash
git clone https://github.com/Garr1k/obsidian-ai-studio.git
cd obsidian-ai-studio
python scripts/setup_source_repo.py
python scripts/build_catalog.py
uv run --with streamlit streamlit run app.py --server.headless true
```

If you do not use `uv`:

```bash
python -m pip install -r requirements.txt
streamlit run app.py --server.headless true
```

## Dashboard tabs

### Overview

Shows project statistics and the recommended starter stack.

### Projects

A searchable catalog of projects from `Hands-On-AI-Engineering` with category, complexity, dependencies, UI framework, required API keys, and README previews.

### Module launcher

Launches selected modules via `scripts/launch_module.py`. API keys are read from `.env`.

Create a local `.env` from the template:

```bash
cp .env.example .env
```

On Windows cmd:

```cmd
copy .env.example .env
```

Then fill in the keys you need, for example:

```env
OPENROUTER_API_KEY=...
FIRECRAWL_API_KEY=...
GEMINI_API_KEY=...
TAVILY_API_KEY=...
MISTRAL_API_KEY=...
```

`.env` is ignored by Git.

### Module results

Scans:

```text
artifacts/<module_slug>/*.md|*.txt|*.json
.runtime/*.log
```

Then lets you preview and export a result into Obsidian in one click.

### Export to Obsidian

Manually paste any agent output, choose a report type/template, and save it as Markdown.

### Decisions

Shows the product/architecture direction for the local AI Studio workflow.

## Standard module output format

Any module or wrapper should save durable outputs under:

```text
artifacts/<module_slug>/
```

Use the CLI writer:

```bash
python scripts/write_artifact.py startup_analyst \
  --title "Mistral market scan" \
  --source "startup_analyst" \
  --tag startup \
  --content-file result.md
```

Or pipe output through stdin:

```bash
some_command | python scripts/write_artifact.py startup_analyst --title "Agent output"
```

When modules are launched through `scripts/launch_module.py`, they receive:

```text
OAIS_ARTIFACTS_DIR
OAIS_MODULE_ARTIFACTS_DIR
OAIS_MODULE_SLUG
```

A module can write directly to `OAIS_MODULE_ARTIFACTS_DIR`.

## Collect and export results

List collected outputs:

```bash
python scripts/collect_results.py list
```

Show the latest output for a module:

```bash
python scripts/collect_results.py show-latest startup_analyst
```

Export the latest output into Obsidian:

```bash
python scripts/collect_results.py export-latest startup_analyst
```

Known module-to-template defaults:

```text
startup_analyst                  -> startup-analysis
competitive_intelligence_agent   -> competitor-battlecard
youtube_transcript_rag           -> youtube-summary
```

## Export a report manually

```bash
python scripts/export_report.py \
  --title "Mistral AI analysis" \
  --module startup_analyst \
  --type startup-analysis \
  --template startup-analysis \
  --source https://mistral.ai \
  --tag startup \
  --tag due-diligence \
  --content-file result.md
```

By default, reports are saved to the local Obsidian project folder configured in `src/obsidian_exporter.py`.

## Testing

```bash
uv run --with pytest pytest tests -q
```

Current verified status:

```text
21 passed
```

## Notes about the upstream repository

This project uses `Hands-On-AI-Engineering` as an upstream source for examples and module prototypes, but does not redistribute the full upstream repository in this Git repository. Use `scripts/setup_source_repo.py` to clone it locally.

## Security

- Do not commit `.env`.
- Do not commit real API keys.
- Runtime logs and `.runtime/` are ignored.
- `vendor/` is ignored because it is a local clone of the upstream source repository.

## License

MIT for the Obsidian AI Studio wrapper code in this repository. Upstream modules remain governed by their own upstream repository terms.
