"""Step 6: after a run where at least one brand merged, ask Vercel to rebuild the site (a deploy hook is a secret URL)."""

from __future__ import annotations

import httpx

from .config import USER_AGENT


def should_deploy(status: str) -> bool:
    """Rebuild after a success or a partial run. A brand that failed or was skipped keeps its old rows
    (nothing is closed on a failed run), so the site is still correct; only a run with no good brand skips it."""
    return status in ("success", "partial")


def trigger(url: str, client: httpx.Client | None = None) -> None:
    """POST to the hook. Raises on failure; the URL is never put in the error text (it is a secret)."""
    own = client is None
    client = client or httpx.Client(timeout=30, headers={"User-Agent": USER_AGENT})
    try:
        resp = client.post(url)
        resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"deploy hook answered {e.response.status_code}") from None
    except httpx.HTTPError as e:
        raise RuntimeError(f"deploy hook unreachable ({type(e).__name__})") from None
    finally:
        if own:
            client.close()
