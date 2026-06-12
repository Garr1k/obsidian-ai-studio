import os
from pathlib import Path

from src.result_collector import (
    collect_results,
    latest_results_by_module,
    preferred_report_type_for_module,
    preferred_template_for_module,
    read_result_content,
)


def test_preferred_template_mapping_for_known_modules():
    assert preferred_template_for_module("startup_analyst") == "startup-analysis"
    assert preferred_template_for_module("competitive_intelligence_agent") == "competitor-battlecard"
    assert preferred_template_for_module("youtube_transcript_rag") == "youtube-summary"
    assert preferred_template_for_module("unknown") is None
    assert preferred_report_type_for_module("unknown") == "custom"


def test_collect_results_discovers_artifacts_and_runtime_logs(tmp_path: Path):
    artifacts = tmp_path / "artifacts"
    runtime = tmp_path / ".runtime"
    module_artifacts = artifacts / "startup_analyst"
    module_artifacts.mkdir(parents=True)
    manifest = module_artifacts / "manifest.json"
    manifest.write_text("[]", encoding="utf-8")
    report = module_artifacts / "mistral-analysis.md"
    report.write_text("# Mistral Analysis\nUseful agent output.", encoding="utf-8")
    log = runtime / "startup_analyst.log"
    log.parent.mkdir(parents=True)
    log.write_text("boot\nfinal answer from module log\n", encoding="utf-8")

    results = collect_results(root=tmp_path)

    assert [r.kind for r in results] == ["artifact", "log"]
    assert results[0].module_slug == "startup_analyst"
    assert results[0].title == "mistral-analysis"
    assert results[0].path == report
    assert results[1].path == log


def test_latest_results_by_module_prefers_newest_artifact(tmp_path: Path):
    artifacts = tmp_path / "artifacts" / "startup_analyst"
    artifacts.mkdir(parents=True)
    old = artifacts / "old.md"
    new = artifacts / "new.md"
    old.write_text("old", encoding="utf-8")
    new.write_text("new", encoding="utf-8")
    old_mtime = 1_700_000_000
    new_mtime = 1_700_000_100
    os.utime(old, (old_mtime, old_mtime))
    os.utime(new, (new_mtime, new_mtime))

    latest = latest_results_by_module(root=tmp_path)

    assert latest["startup_analyst"].path == new
    assert latest["startup_analyst"].title == "new"


def test_read_result_content_tails_large_logs(tmp_path: Path):
    log = tmp_path / ".runtime" / "youtube_transcript_rag.log"
    log.parent.mkdir(parents=True)
    log.write_text("\n".join(f"line {i}" for i in range(200)), encoding="utf-8")

    result = collect_results(root=tmp_path)[0]
    content = read_result_content(result, max_chars=200)

    assert "line 199" in content
    assert "line 0" not in content
