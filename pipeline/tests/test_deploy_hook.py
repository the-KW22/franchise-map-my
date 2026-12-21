import httpx
import pytest
import respx
from typer.testing import CliRunner

from franchise_pipeline import cli, deploy_hook, runner

HOOK = "https://api.vercel.com/v1/integrations/deploy/prj_x/secrettoken"


def test_a_run_with_at_least_one_good_brand_deploys():
    assert deploy_hook.should_deploy("success")
    assert deploy_hook.should_deploy("partial")
    assert not deploy_hook.should_deploy("failed")


@respx.mock
def test_posts_to_the_hook():
    route = respx.post(HOOK).mock(return_value=httpx.Response(201, json={}))
    deploy_hook.trigger(HOOK)
    assert route.call_count == 1


@respx.mock
def test_failure_does_not_leak_the_secret_url():
    respx.post(HOOK).mock(return_value=httpx.Response(500))
    with pytest.raises(RuntimeError) as e:
        deploy_hook.trigger(HOOK)
    assert "secrettoken" not in str(e.value) and "500" in str(e.value)


def _run(monkeypatch, tmp_path, results, hook=HOOK, args=()):
    monkeypatch.setenv("PIPELINE_BRANDS_FILE", str(tmp_path / "b.yaml"))
    if hook:
        monkeypatch.setenv("VERCEL_DEPLOY_HOOK_URL", hook)
    else:
        monkeypatch.delenv("VERCEL_DEPLOY_HOOK_URL", raising=False)
    monkeypatch.setattr(cli, "_brands", lambda arg: (cli.load_settings(), []))
    monkeypatch.setattr(runner, "run_pipeline", lambda *a, **k: (1, results, "REPORT"))
    out = tmp_path / "summary.md"
    res = CliRunner().invoke(cli.app, ["run", "--deploy", "--summary-file", str(out), *args])
    return res, out.read_text(encoding="utf-8")


@respx.mock
def test_cli_deploys_after_success_and_writes_summary(monkeypatch, tmp_path):
    route = respx.post(HOOK).mock(return_value=httpx.Response(201))
    res, summary = _run(monkeypatch, tmp_path, {"a": {"status": "ok"}})
    assert res.exit_code == 0 and route.call_count == 1
    assert "REPORT" in summary and "triggered" in summary


@respx.mock
def test_cli_deploys_after_a_skipped_brand_but_stays_red(monkeypatch, tmp_path):
    route = respx.post(HOOK).mock(return_value=httpx.Response(201))
    res, summary = _run(monkeypatch, tmp_path, {"a": {"status": "ok"}, "b": {"status": "skipped"}})
    assert res.exit_code == 1 and route.call_count == 1 and "triggered" in summary


@respx.mock
def test_cli_does_not_deploy_when_every_brand_failed(monkeypatch, tmp_path):
    route = respx.post(HOOK).mock(return_value=httpx.Response(201))
    res, summary = _run(
        monkeypatch, tmp_path, {"a": {"status": "failed"}, "b": {"status": "skipped"}}
    )
    assert res.exit_code == 1 and route.call_count == 0 and "not triggered" in summary


@respx.mock
def test_cli_fails_the_job_when_the_hook_fails(monkeypatch, tmp_path):
    respx.post(HOOK).mock(return_value=httpx.Response(500))
    res, summary = _run(monkeypatch, tmp_path, {"a": {"status": "ok"}})
    assert res.exit_code == 1 and "FAILED" in summary and "secrettoken" not in summary


def test_cli_without_a_hook_url_just_says_so(monkeypatch, tmp_path):
    res, summary = _run(monkeypatch, tmp_path, {"a": {"status": "ok"}}, hook=None)
    assert res.exit_code == 0 and "not set" in summary
