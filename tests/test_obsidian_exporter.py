from pathlib import Path

from src.obsidian_exporter import ReportInput, build_report_markdown, export_report, slugify


def test_slugify_creates_safe_filename_slug():
    assert slugify("Mistral AI: Startup Analysis!") == "mistral-ai-startup-analysis"
    assert slugify("  YouTube/RAG demo  ") == "youtube-rag-demo"


def test_build_report_markdown_contains_frontmatter_links_and_content():
    report = ReportInput(
        title="Mistral AI analysis",
        module_slug="startup_analyst",
        report_type="startup-analysis",
        source="https://mistral.ai",
        content="# Executive Summary\nMistral is a frontier AI company.",
        tags=["startup", "due-diligence"],
    )

    markdown = build_report_markdown(report)

    assert "type: ai-agent-report" in markdown
    assert "module: startup_analyst" in markdown
    assert "# Mistral AI analysis" in markdown
    assert "[[startup_analyst]]" in markdown
    assert "https://mistral.ai" in markdown
    assert "# Executive Summary" in markdown
    assert "#startup" in markdown


def test_export_report_writes_markdown_into_reports_folder(tmp_path: Path):
    report = ReportInput(
        title="Competitive Battlecard Example",
        module_slug="competitive_intelligence_agent",
        report_type="competitor-battlecard",
        source="manual paste",
        content="## Battlecard\n- Win on speed.",
        tags=["competitive-intelligence"],
    )

    result = export_report(report, notes_dir=tmp_path)

    assert result.exists()
    assert result.parent == tmp_path / "reports"
    assert result.name.startswith("competitive-battlecard-example")
    text = result.read_text(encoding="utf-8")
    assert "## Battlecard" in text
    assert "[[competitive_intelligence_agent]]" in text
