"""Step 5: the run report. Printed, and the same numbers are saved in pipeline_runs.brand_results."""

from __future__ import annotations

from datetime import datetime


def overall_status(results: dict[str, dict]) -> str:
    statuses = [r["status"] for r in results.values()]
    if statuses and all(s == "ok" for s in statuses):
        return "success"
    return "partial" if "ok" in statuses else "failed"


def exit_code(results: dict[str, dict]) -> int:
    """Non-zero when any brand failed or was skipped as suspicious, so a scheduled run turns red."""
    return 0 if all(r["status"] == "ok" for r in results.values()) else 1


def _delta(r: dict) -> str:
    if r["status"] != "ok" or r.get("previous") is None:
        return "-"
    d = r["merged"] - r["previous"]
    return f"{d:+d}"


def render(
    run_id: int | str,
    status: str,
    results: dict[str, dict],
    started: datetime | None = None,
    finished: datetime | None = None,
) -> str:
    head = f"Run {run_id}: {status}"
    if started and finished:
        head += f" ({(finished - started).total_seconds() / 60:.1f} min)"
    cols = ["brand", "status", "fetched", "kept", "geocoded", "approx", "rejected", "merged", "vs last", "new",
            "closed", "no area"]  # fmt: skip
    rows = []
    for brand, r in sorted(results.items()):
        rows.append([
            brand, r["status"], r.get("fetched", 0), r.get("kept", 0), r.get("geocoded", 0),
            r.get("approximate", 0), r.get("rejected", 0), r.get("merged", 0), _delta(r), r.get("new", 0), r.get("closed", 0),
            r.get("no_area", 0),
        ])  # fmt: skip
    widths = [max(len(str(x)) for x in [c, *[row[i] for row in rows]]) for i, c in enumerate(cols)]

    def line(cells) -> str:
        return "  ".join(str(c).ljust(w) for c, w in zip(cells, widths, strict=False)).rstrip()

    out = [head, "", line(cols), line(["-" * w for w in widths]), *[line(r) for r in rows]]
    problems = [
        f"  {b}: {r['status']}: {r.get('error') or r.get('reason')}"
        for b, r in sorted(results.items())
        if r["status"] != "ok"
    ]
    if problems:
        out += ["", "Needs attention:", *problems]
    totals = sum(r.get("merged", 0) for r in results.values())
    out += ["", f"{totals} outlets merged across {len(results)} brand(s)."]
    return "\n".join(out)
