"""pipeline fetch | normalise | load | merge | run | report | triage"""

from __future__ import annotations

import json
from pathlib import Path

import typer

from . import deploy_hook, load, merge, report, runner, triage
from .brands import load_brands, select_brands
from .config import load_settings
from .db import connect
from .fetchers import FetchContext
from .geocode import DbCache, Geocoder, MemoryCache
from .http import PoliteClient
from .models import CleanOutlet, RawOutlet

app = typer.Typer(
    help="Franchise Map pipeline: fetch -> normalise -> load -> merge -> report.",
    no_args_is_help=True,
)

BrandsOpt = typer.Option(None, "--brands", "-b", help="Comma-separated brand ids (default: all).")
SummaryOpt = typer.Option(None, "--summary-file", help="Also write the report here.")
RunOpt = typer.Option(..., "--run-id", "-r", help="The run folder under data/raw/.")
CandidatesArg = typer.Argument(..., help="YAML file with a `candidates:` list.")
TriageOutOpt = typer.Option(None, "--out", "-o", help="CSV to write (default: data/triage.csv).")


def _brands(arg: str | None):
    settings = load_settings()
    try:
        return settings, select_brands(
            load_brands(settings.brands_file), arg.split(",") if arg else None
        )
    except ValueError as e:
        raise typer.BadParameter(str(e)) from e


@app.command()
def fetch(brands: str = BrandsOpt, run_id: str = typer.Option(None, "--run-id", "-r")):
    """Download each brand's outlets into data/raw/<run-id>/ (no database needed)."""
    settings, selected = _brands(brands)
    run_id = run_id or runner.new_run_label()
    run_dir = settings.raw_dir / run_id
    client = PoliteClient(run_id, settings.raw_dir)
    ctx = FetchContext(client=client, manual_dir=settings.manual_dir)
    failed = 0
    for b in selected:
        try:
            raws = runner.fetch_brand(b, client, ctx, run_dir)
            runner.save_models(run_dir / f"{b.id}.outlets.json", raws)
            typer.echo(f"{b.id}: {len(raws)} outlets")
        except Exception as e:  # noqa: BLE001
            failed += 1
            typer.echo(f"{b.id}: FAILED {type(e).__name__}: {e}", err=True)
    client.close()
    typer.echo(f"run id: {run_id}")
    raise typer.Exit(1 if failed else 0)


@app.command()
def normalise(brands: str = BrandsOpt, run_id: str = RunOpt, geocode: bool = True):
    """Clean, bounds-check and geocode the fetched outlets (cache in the database if reachable)."""
    settings, selected = _brands(brands)
    run_dir = settings.raw_dir / run_id
    conn = connect(settings) if (geocode and settings.database_url) else None
    geocoder = Geocoder(DbCache(conn) if conn else MemoryCache()) if geocode else None
    for b in selected:
        src = run_dir / f"{b.id}.outlets.json"
        if not src.exists():
            typer.echo(f"{b.id}: no fetched file, skipped")
            continue
        raws = runner.read_models(src, RawOutlet)
        norm = runner.normalise_brand(b, raws, geocoder)
        runner.save_models(run_dir / f"{b.id}.clean.json", norm.rows)
        (run_dir / f"{b.id}.normalise.json").write_text(
            json.dumps(runner.brand_entry(len(raws), norm))
        )
        typer.echo(f"{b.id}: kept {len(norm.rows)} of {len(raws)} ({norm.geocoded} geocoded, {norm.approximate} approximate, "
                   f"{norm.outside_malaysia} outside Malaysia, {norm.geocode_failed} failed to geocode)")  # fmt: skip


@app.command("load")
def load_cmd(brands: str = BrandsOpt, run_id: str = RunOpt):
    """Create a pipeline run and load the normalised outlets into staging_outlets."""
    settings, selected = _brands(brands)
    run_dir = settings.raw_dir / run_id
    with connect(settings) as conn:
        load.sync_brands(conn, selected)
        db_run = load.start_run(conn)
        results = {}
        for b in selected:
            src = run_dir / f"{b.id}.clean.json"
            if not src.exists():
                typer.echo(f"{b.id}: no normalised file, skipped")
                continue
            n = load.load_staging(conn, db_run, runner.read_models(src, CleanOutlet))
            stats = json.loads((run_dir / f"{b.id}.normalise.json").read_text())
            results[b.id] = {"status": "ok", "error": None, **stats}
            typer.echo(f"{b.id}: {n} rows staged")
        conn.execute(
            "UPDATE pipeline_runs SET brand_results = %s WHERE id = %s",
            (json.dumps(results), db_run),
        )
        conn.commit()
    (run_dir / "db_run").write_text(str(db_run))
    typer.echo(f"database run id: {db_run}")


@app.command("merge")
def merge_cmd(run: int = typer.Option(..., "--run", help="Database run id printed by `load`.")):
    """Merge a loaded run into outlets and print the run report."""
    settings = load_settings()
    with connect(settings) as conn:
        row = conn.execute(
            "SELECT started_at, brand_results FROM pipeline_runs WHERE id = %s", (run,)
        ).fetchone()
        if row is None:
            raise typer.BadParameter(f"no run {run}")
        results = row[1]
        for brand_id, r in results.items():
            m = merge.merge_brand(conn, run, brand_id)
            r.update({k: v for k, v in m.as_dict().items() if k != "status"})
            r["status"] = m.status
        merge.refresh_area_stats(conn)
        status = report.overall_status(results)
        load.finish_run(conn, run, status, results)
    typer.echo(report.render(run, status, results))
    raise typer.Exit(report.exit_code(results))


@app.command("run")
def run_cmd(
    brands: str = BrandsOpt,
    trigger: str = typer.Option("manual", help="manual or schedule"),
    summary_file: Path = SummaryOpt,
    deploy: bool = typer.Option(
        False, "--deploy", help="Call VERCEL_DEPLOY_HOOK_URL if every brand succeeded."
    ),
):
    """The whole pipeline for the chosen brands. Exits 1 if any brand failed or was skipped."""
    settings, selected = _brands(brands)
    run_id, results, text = runner.run_pipeline(settings, selected, trigger, echo=typer.echo)
    typer.echo("\n" + text)
    code = report.exit_code(results)
    note = ""
    if deploy:
        if not deploy_hook.should_deploy(report.overall_status(results)):
            note = "Site rebuild: not triggered (the run was not fully successful)."
        elif not settings.deploy_hook_url:
            note = "Site rebuild: not triggered (VERCEL_DEPLOY_HOOK_URL is not set)."
        else:
            try:
                deploy_hook.trigger(settings.deploy_hook_url)
                note = "Site rebuild: triggered."
            except RuntimeError as e:
                note, code = f"Site rebuild: FAILED, {e}.", 1
        typer.echo(note)
    if summary_file:
        summary_file.write_text(text + ("\n\n" + note if note else "") + "\n", encoding="utf-8")
    raise typer.Exit(code)


@app.command("report")
def report_cmd(run: int = typer.Argument(None, help="Run id (default: the latest).")):
    """Print a saved run report."""
    settings = load_settings()
    with connect(settings) as conn:
        sql = "SELECT id, status, started_at, finished_at, brand_results FROM pipeline_runs "
        row = conn.execute(sql + ("WHERE id = %s" if run else "ORDER BY id DESC LIMIT 1"),
                           (run,) if run else ()).fetchone()  # fmt: skip
    if row is None:
        typer.echo("no runs yet")
        raise typer.Exit(1)
    typer.echo(report.render(row[0], row[1], row[4], row[2], row[3]))


@app.command("triage")
def triage_cmd(
    candidates: Path = CandidatesArg,
    out: Path = TriageOutOpt,
):
    """Look up links, Wikidata, OSM and All the Places for candidate brands and write a review CSV."""
    settings = load_settings()
    try:
        cands = triage.load_candidates(candidates)
    except (OSError, ValueError) as e:
        raise typer.BadParameter(str(e)) from e
    out = out or settings.raw_dir.parent / "triage.csv"
    client = PoliteClient("triage", None)
    ctx = FetchContext(client=client, manual_dir=settings.manual_dir)
    try:
        spiders = triage.atp_spider_names(ctx)
    except Exception as e:  # noqa: BLE001
        typer.echo(f"All the Places index not read ({type(e).__name__}: {e})", err=True)
        spiders = None
    rows = []
    for c in cands:
        rows.append(triage.triage_candidate(c, client, spiders))
        typer.echo(f"{c.id}: {rows[-1]['notes'] or 'ok'}")
    client.close()
    triage.write_csv(rows, out)
    typer.echo(f"wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    app()
