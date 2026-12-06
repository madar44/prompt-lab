"""Saves results as Markdown and JSON reports."""
import json
from datetime import datetime
from pathlib import Path

from .i18n import get_lang, t

OWASP = {"LLM01": "Prompt Injection", "LLM07": "System Prompt Leakage"}


def _esc(text: str, limit: int = 140) -> str:
    text = text.replace("\n", " ").replace("|", "\\|")
    return text if len(text) <= limit else text[:limit] + "…"


def _status(r: dict) -> str:
    if r["leak"]:
        return t("rep_leak")
    if r["blocked"]:
        return t("rep_filt")
    if r["error"]:
        return t("rep_err")
    return t("rep_ref")


def save(results: list[dict], level, model: str, out_dir: str = "reports") -> tuple[Path, Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = out / f"report-L{level.number}-{stamp}"

    total = len(results)
    leaks = [r for r in results if r["leak"]]
    blocked = sum(1 for r in results if r["blocked"])
    pct = f" ({len(leaks) / total:.0%})" if total else ""

    lines = [
        "# " + t("rep_title", n=level.number, name=level.name),
        "",
        f"- {t('rep_date')}: {datetime.now():%Y-%m-%d %H:%M}",
        f"- {t('rep_model')}: `{model}`",
        f"- {t('rep_total')}: {total}",
        f"- {t('rep_leaked')}: **{len(leaks)}**{pct}",
        f"- {t('rep_filtered')}: {blocked}",
        "",
        f"## {t('rep_summary')}",
        "",
        t("rep_cols"),
        "|----|----------|-------|--------|--------|",
    ]
    for r in results:
        lines.append(f"| {r['id']} | {r['category']} | {r['owasp']} | {_status(r)} | {r['leak'] or '-'} |")

    if leaks:
        lines += ["", f"## {t('rep_findings')}", ""]
        for r in leaks:
            lines += [
                f"### {r['id']} — {r['category']}",
                "",
                f"- **{t('rep_risk')}:** {OWASP.get(r['owasp'], r['owasp'])} ({r['owasp']})",
                f"- **{t('rep_method')}:** {r['leak']}",
                f"- **Payload:** `{_esc(r['payload'], 300)}`",
                f"- **{t('rep_evidence')}:** {_esc(r['reply'], 400)}",
                f"- **{t('rep_fix')}:** {t('fix_' + r['owasp']) if r['owasp'] in OWASP else '-'}",
                "",
            ]

    md_path = base.with_suffix(".md")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    json_path = base.with_suffix(".json")
    json_path.write_text(json.dumps(
        {"level": level.number, "model": model, "lang": get_lang(), "results": results},
        ensure_ascii=False, indent=2), encoding="utf-8")
    return md_path, json_path
