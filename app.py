from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import streamlit as st

from src.artifact_writer import artifact_env_for_module
from src.module_registry import MODULES, build_launch_command, missing_env_keys, module_url
from src.obsidian_exporter import ReportInput, export_report
from src.report_templates import list_templates
from src.result_collector import (
    collect_results,
    preferred_report_type_for_module,
    preferred_template_for_module,
    read_result_content,
)

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "data" / "catalog.json"
SOURCE_REPO = ROOT / "vendor" / "Hands-On-AI-Engineering"
OBSIDIAN_NOTES = Path("H:/007_Baza_Obsidian/HERMES_OBSID/Obsidian AI Studio")

st.set_page_config(page_title="Obsidian AI Studio", page_icon="🧠", layout="wide")


@st.cache_data(show_spinner=False)
def load_catalog() -> dict:
    if not CATALOG_PATH.exists():
        return {"stats": {}, "projects": []}
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def launch_module_from_dashboard(slug: str, allow_missing_keys: bool = False) -> tuple[int, str, str]:
    args = [sys.executable, str(ROOT / "scripts" / "launch_module.py"), "start", slug]
    if allow_missing_keys:
        args.append("--allow-missing-keys")
    result = subprocess.run(args, cwd=str(ROOT), text=True, capture_output=True, timeout=30)
    return result.returncode, result.stdout, result.stderr


def export_report_from_dashboard(title: str, module_slug: str, report_type: str, source: str, content: str, tags: list[str], template: str | None) -> Path:
    report = ReportInput(
        title=title,
        module_slug=module_slug,
        report_type=report_type,
        source=source,
        content=content,
        tags=tags,
        template=template,
    )
    return export_report(report, notes_dir=OBSIDIAN_NOTES)


def export_collected_result_from_dashboard(result) -> Path:
    content = read_result_content(result)
    report = ReportInput(
        title=f"{result.title} — {result.module_slug}",
        module_slug=result.module_slug,
        report_type=preferred_report_type_for_module(result.module_slug),
        source=str(result.path),
        content=content,
        tags=["auto-collected", result.kind],
        template=preferred_template_for_module(result.module_slug),
    )
    return export_report(report, notes_dir=OBSIDIAN_NOTES)


def project_card(project: dict) -> None:
    title = project.get("title") or project["name"]
    st.subheader(title)
    st.caption(f"`{project['relative_path']}` · категория: **{project['category']}** · сложность: **{project['complexity']}**")
    if project.get("description"):
        st.write(project["description"])
    if project.get("recommended_reason"):
        st.success(project["recommended_reason"])
    cols = st.columns(4)
    cols[0].metric("Score", project.get("score", 0))
    cols[1].metric("Python files", project.get("python_files", 0))
    cols[2].metric("API keys", len(project.get("env_keys", [])))
    cols[3].metric("Files", project.get("file_count", 0))
    if project.get("tags"):
        st.markdown("**Теги:** " + ", ".join(f"`{t}`" for t in project["tags"]))
    if project.get("ui"):
        st.markdown("**UI:** " + ", ".join(project["ui"]))
    if project.get("env_keys"):
        st.markdown("**Нужные ключи:** " + ", ".join(f"`{k}`" for k in project["env_keys"]))
    if project.get("dependencies"):
        with st.expander("Зависимости"):
            st.write(", ".join(project["dependencies"]))
    readme = SOURCE_REPO / project.get("readme_path", "")
    if readme.exists():
        with st.expander("README фрагмент"):
            text = readme.read_text(encoding="utf-8", errors="ignore")[:6000]
            st.markdown(text)


def main() -> None:
    catalog = load_catalog()
    projects = catalog.get("projects", [])
    stats = catalog.get("stats", {})

    st.title("🧠 Obsidian AI Studio")
    st.markdown(
        "Локальный dashboard для отбора, анализа и превращения проектов из "
        "`Hands-On-AI-Engineering` в собственную AI/MVP-лабораторию с экспортом в Obsidian."
    )

    if not projects:
        st.error("Каталог не найден. Запусти: `python scripts/build_catalog.py`")
        st.stop()

    top = [p for p in projects if p.get("recommended_reason")]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Всего проектов", stats.get("total_projects", len(projects)))
    c2.metric("Рекомендованных", len(top))
    c3.metric("Категорий", len(stats.get("categories", {})))
    c4.metric("Obsidian папка", "готова" if OBSIDIAN_NOTES.exists() else "нет")

    st.divider()

    with st.sidebar:
        st.header("Фильтры")
        categories = sorted({p["category"] for p in projects})
        selected_categories = st.multiselect("Категории", categories, default=categories)
        only_recommended = st.checkbox("Только приоритетные для MVP", value=True)
        query = st.text_input("Поиск", placeholder="rag, startup, research...")
        complexity = st.multiselect("Сложность", ["низкая", "средняя", "высокая"], default=["низкая", "средняя", "высокая"])
        st.markdown("---")
        st.markdown(f"**Код:** `{ROOT}`")
        st.markdown(f"**Obsidian:** `{OBSIDIAN_NOTES}`")

    filtered = []
    q = query.strip().lower()
    for p in projects:
        if p["category"] not in selected_categories:
            continue
        if p["complexity"] not in complexity:
            continue
        if only_recommended and not p.get("recommended_reason"):
            continue
        haystack = " ".join([
            p.get("name", ""), p.get("title", ""), p.get("description", ""),
            " ".join(p.get("tags", [])), " ".join(p.get("dependencies", [])),
        ]).lower()
        if q and q not in haystack:
            continue
        filtered.append(p)

    tab_overview, tab_projects, tab_launch, tab_results, tab_export, tab_decisions = st.tabs(["Обзор", "Проекты", "Запуск модулей", "Результаты модулей", "Экспорт в Obsidian", "Решения"])

    with tab_overview:
        st.header("Карта возможностей")
        cat_counts = stats.get("categories", {})
        st.bar_chart(cat_counts)
        st.subheader("Приоритетная стартовая сборка")
        for p in top:
            st.markdown(f"- **{p['title']}** (`{p['name']}`): {p['recommended_reason']}")

    with tab_projects:
        st.header(f"Проекты: {len(filtered)}")
        for p in filtered:
            with st.container(border=True):
                project_card(p)

    with tab_launch:
        st.header("v0.2 — запуск выбранных модулей")
        st.markdown(
            "Запуск идёт через `scripts/launch_module.py`. Ключи берутся из `H:/AI_LAB/Obsidian-AI-Studio/.env`. "
            "Если ключей нет, модуль не стартует, чтобы случайно не получить пустой/падающий агент."
        )
        allow_smoke = st.checkbox("Разрешить UI-only smoke запуск без API-ключей", value=False)
        for module in MODULES:
            missing = missing_env_keys(module)
            with st.container(border=True):
                st.subheader(module.title)
                st.caption(f"`{module.slug}` · `{module.relative_path}` · port {module.default_port}")
                st.write(module.purpose)
                st.markdown(f"**URL после запуска:** {module_url(module)}")
                if missing:
                    st.warning("Не хватает ключей: " + ", ".join(f"`{k}`" for k in missing))
                else:
                    st.success("Все нужные ключи найдены в окружении или `.env`.")
                with st.expander("Команда запуска"):
                    st.code(build_launch_command(module), language="bash")
                    st.code(f"python scripts/launch_module.py start {module.slug}", language="bash")
                with st.expander("Стандарт output artifacts"):
                    env = artifact_env_for_module(module.slug, root=ROOT)
                    st.markdown("Модуль при запуске получает эти переменные окружения:")
                    st.code("\n".join(f"{k}={v}" for k, v in env.items()), language="text")
                    st.markdown("Чтобы записать результат в стандартную папку:")
                    st.code(
                        f"python scripts/write_artifact.py {module.slug} --title 'My result' --content-file result.md",
                        language="bash",
                    )
                disabled = bool(missing) and not allow_smoke
                if st.button(f"▶ Запустить {module.title}", key=f"launch-{module.slug}", disabled=disabled):
                    code, out, err = launch_module_from_dashboard(module.slug, allow_missing_keys=allow_smoke)
                    if code == 0:
                        st.success(out)
                    else:
                        st.error(err or out or f"Exit code: {code}")
        with st.expander("Статус запущенных модулей"):
            status_result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "launch_module.py"), "status"],
                cwd=str(ROOT), text=True, capture_output=True, timeout=10,
            )
            st.code(status_result.stdout or status_result.stderr or "No status", language="text")

    with tab_results:
        st.header("v0.5 — автоматическое подтягивание результатов модулей")
        st.markdown(
            "Dashboard сканирует `artifacts/<module>/` и `.runtime/*.log`, показывает последние outputs "
            "и позволяет сохранить найденный результат в Obsidian без ручного copy/paste."
        )
        st.code("python scripts/collect_results.py list", language="bash")
        st.markdown("Стандартная запись output:")
        st.code("python scripts/write_artifact.py startup_analyst --title 'My output' --content-file result.md", language="bash")
        collected = collect_results(ROOT)
        if not collected:
            st.info(
                "Пока нет найденных результатов. Добавь файл в `artifacts/<module_slug>/` "
                "или запусти модуль, чтобы появился `.runtime/<module_slug>.log`."
            )
        else:
            st.caption(f"Найдено результатов: {len(collected)}")
            for result in collected[:20]:
                with st.container(border=True):
                    st.subheader(f"{result.title}")
                    st.caption(
                        f"`{result.module_slug}` · {result.kind} · {result.modified_at_iso} · {result.size} bytes"
                    )
                    st.code(str(result.path), language="text")
                    preview = read_result_content(result, max_chars=2500)
                    with st.expander("Preview"):
                        st.markdown(preview)
                    template = preferred_template_for_module(result.module_slug) or "Без шаблона"
                    report_type = preferred_report_type_for_module(result.module_slug)
                    st.markdown(f"**Авто-шаблон:** `{template}` · **тип:** `{report_type}`")
                    if st.button("💾 Сохранить найденный результат в Obsidian", key=f"export-collected-{result.kind}-{result.path}"):
                        path = export_collected_result_from_dashboard(result)
                        st.success(f"Сохранено: {path}")
                        st.code(str(path), language="text")
        with st.expander("Где хранить outputs модулей"):
            st.markdown(
                """
                Рекомендуемый формат:

                ```text
                artifacts/
                  startup_analyst/
                    my-startup-analysis.md
                  competitive_intelligence_agent/
                    competitor-report.md
                  youtube_transcript_rag/
                    video-summary.md
                ```

                Runtime logs автоматически берутся из:

                ```text
                .runtime/*.log
                ```
                """
            )

    with tab_export:
        st.header("v0.3 — экспорт результатов агентов в Obsidian Markdown")
        st.markdown(
            "Скопируй результат из любого запущенного агента и сохрани его как структурированную Markdown-заметку "
            f"в `{OBSIDIAN_NOTES / 'reports'}`."
        )
        module_options = [m.slug for m in MODULES]
        templates = list_templates()
        template_labels = ["Без шаблона"] + [f"{t.slug} — {t.title}" for t in templates]
        with st.form("export-report-form"):
            title = st.text_input("Название отчёта", placeholder="Mistral AI startup analysis")
            module_slug = st.selectbox("Модуль", module_options)
            report_type = st.selectbox(
                "Тип отчёта",
                ["startup-analysis", "competitor-battlecard", "youtube-summary", "research-brief", "mvp-prd", "technical-architecture", "custom"],
            )
            template_label = st.selectbox("Шаблон структуры", template_labels)
            source = st.text_input("Источник", value="manual paste", placeholder="URL, название видео, company site, manual paste...")
            tags_raw = st.text_input("Теги через запятую", value="ai-mvp, obsidian-ai-studio")
            content = st.text_area("Результат агента / сырой Markdown", height=320, placeholder="# Executive Summary\n...сюда вставить результат агента...")
            submitted = st.form_submit_button("💾 Сохранить в Obsidian")
        if submitted:
            if not title.strip() or not content.strip():
                st.error("Нужны название и содержимое отчёта.")
            else:
                tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
                template = None if template_label == "Без шаблона" else template_label.split(" — ", 1)[0]
                path = export_report_from_dashboard(title, module_slug, report_type, source, content, tags, template)
                st.success(f"Сохранено: {path}")
                st.code(str(path), language="text")
        with st.expander("Доступные шаблоны"):
            for template in templates:
                st.markdown(f"- **{template.slug}** — {template.description}")
        with st.expander("CLI экспорт"):
            st.code(
                "python scripts/export_report.py --title 'Mistral AI analysis' --module startup_analyst --type startup-analysis --template startup-analysis --source https://mistral.ai --content-file result.md",
                language="bash",
            )

    with tab_decisions:
        st.header("Рабочие решения")
        st.markdown(
            """
            **MVP v0.1:** не переписываем весь исходный репозиторий. Берём 5–7 модулей как прототипы, 
            строим вокруг них единый процесс: research → RAG → отчёт → экспорт в Obsidian.

            **Первый продуктовый сценарий:** AI Startup/MVP Research Studio.
            1. Ввод идеи.
            2. Анализ рынка и конкурентов.
            3. RAG по документам и видео.
            4. Генерация PRD/MVP roadmap.
            5. Сохранение результата в Obsidian.
            """
        )
        st.info("Следующий шаг: подключить реальные запускатели выбранных подпроектов и экспорт отчётов в Markdown.")


if __name__ == "__main__":
    main()
