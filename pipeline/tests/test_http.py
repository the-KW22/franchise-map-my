import json

import httpx
import respx

from franchise_pipeline.config import USER_AGENT
from franchise_pipeline.http import PoliteClient


def make(tmp_path, **kw):
    sleeps: list[float] = []
    now = [0.0]

    def sleep(s):
        sleeps.append(s)
        now[0] += s

    c = PoliteClient("r1", tmp_path, sleep=sleep, clock=lambda: now[0], **kw)
    return c, sleeps


@respx.mock
def test_sends_user_agent_and_throttles_per_host(tmp_path):
    route = respx.get(url__regex=r"https://a\.example/.*").mock(
        return_value=httpx.Response(200, text="x")
    )
    respx.get("https://b.example/z").mock(return_value=httpx.Response(200, text="y"))
    c, sleeps = make(tmp_path)
    c.get("https://a.example/1")
    c.get("https://b.example/z")  # other host: no wait
    assert sleeps == []
    c.get("https://a.example/2")  # same host straight after: waits ~1 s
    assert len(sleeps) == 1 and 0.99 <= sleeps[0] <= 1.0
    assert route.calls[0].request.headers["user-agent"] == USER_AGENT


@respx.mock
def test_retries_then_succeeds(tmp_path):
    respx.get("https://a.example/").mock(
        side_effect=[
            httpx.Response(503),
            httpx.Response(429, headers={"Retry-After": "5"}),
            httpx.Response(200, text="ok"),
        ]
    )
    c, sleeps = make(tmp_path)
    assert c.get("https://a.example/").text == "ok"
    assert 5.0 in sleeps  # Retry-After honoured


@respx.mock
def test_gives_up_and_never_retries_403(tmp_path):
    route = respx.get("https://a.example/").mock(return_value=httpx.Response(403))
    c, _ = make(tmp_path)
    try:
        c.get("https://a.example/")
    except httpx.HTTPStatusError:
        pass
    else:
        raise AssertionError("403 must raise")
    assert route.call_count == 1


@respx.mock
def test_saves_raw_responses(tmp_path):
    respx.get("https://a.example/1").mock(return_value=httpx.Response(200, json={"a": 1}))
    c, _ = make(tmp_path)
    c.begin_brand("tealive")
    c.get("https://a.example/1")
    path = c.save_raw()
    assert path == tmp_path / "r1" / "tealive.json"
    saved = json.loads(path.read_text())
    assert saved[0]["url"] == "https://a.example/1" and '"a"' in saved[0]["body"]
