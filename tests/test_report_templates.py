from src.obsidian_exporter import ReportInput, build_report_markdown
from src.report_templates import get_template, list_templates, render_template


def test_template_registry_contains_required_v04_templates():
    slugs = {template.slug for template in list_templates()}

    assert slugs >= {
        "startup-analysis",
        "competitor-battlecard",
        "youtube-summary",
        "research-brief",
        "mvp-prd",
        "technical-architecture",
    }


def test_render_template_injects_agent_content_and_standard_sections():
    rendered = render_template(
        "startup-analysis",
        title="Mistral AI analysis",
        source="https://mistral.ai",
        module_slug="startup_analyst",
        agent_output="Mistral builds frontier AI models.",
    )

    assert "# Mistral AI analysis" in rendered
    assert "## Executive Summary" in rendered
    assert "## Key Findings" in rendered
    assert "## Risks" in rendered
    assert "Mistral builds frontier AI models." in rendered
    assert "https://mistral.ai" in rendered


def test_build_report_markdown_can_apply_named_template():
    report = ReportInput(
        title="Competitor Battlecard",
        module_slug="competitive_intelligence_agent",
        report_type="competitor-battlecard",
        source="manual paste",
        content="Competitor is slower but cheaper.",
        tags=["sales"],
        template="competitor-battlecard",
    )

    markdown = build_report_markdown(report)

    assert "## Positioning" in markdown
    assert "## Objection Handling" in markdown
    assert "Competitor is slower but cheaper." in markdown
    assert "template: competitor-battlecard" in markdown


def test_get_template_rejects_unknown_template():
    try:
        get_template("missing-template")
    except KeyError as exc:
        assert "missing-template" in str(exc)
    else:
        raise AssertionError("Expected KeyError for missing template")
