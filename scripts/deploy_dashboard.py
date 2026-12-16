"""Trigger only the configured Render service at an exact tested Git revision."""

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

SERVICE_ID = "srv-dbqsibuc6qcc738987g0"
BUSY_STATUSES = {409, 429}  # a deploy is already running, or too many requests
BUSY_ATTEMPTS = 6
BUSY_WAIT_SECONDS = 60


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def trigger_deploy(hook, revision):
    if not re.fullmatch(r"[0-9a-f]{40}", revision or ""):
        raise ValueError("A full tested Git SHA is required")
    url = urllib.parse.urlsplit(hook or "")
    if (
        url.scheme != "https"
        or url.netloc != "api.render.com"
        or url.path != f"/deploy/{SERVICE_ID}"
        or url.fragment
    ):
        raise ValueError("Deploy hook must target the configured Render service over HTTPS")
    params = urllib.parse.parse_qs(url.query)
    if set(params) != {"key"} or len(params["key"]) != 1 or not params["key"][0]:
        raise ValueError("A valid private Render deploy hook is required")
    query = urllib.parse.urlencode({"key": params["key"][0], "ref": revision})
    request = urllib.request.Request(
        urllib.parse.urlunsplit(url._replace(query=query)), data=b"", method="POST"
    )
    try:
        status, payload = _post(request)
    except urllib.error.HTTPError as error:
        # A status code is not secret; the hook URL and the response body are.
        raise RuntimeError(
            f"Render refused the deploy (HTTP {error.code}); inspect Render before retrying"
        ) from None
    except OSError as error:
        raise RuntimeError(
            f"Could not reach Render ({describe(error)}); inspect Render before retrying"
        ) from None
    if status == 202:
        # Render's "wait" overlap policy: a deploy is already running, this one is queued behind
        # it and starts when it finishes. The answer carries no deploy id (render.com/docs/deploy-hooks).
        return None
    # Every message below names the status and the size, never the hook URL or the body.
    if len(payload) > 65536:
        raise RuntimeError(f"Render answered HTTP {status} with more than 64 KiB; inspect Render")
    try:
        deployment = json.loads(payload).get("deploy", {}).get("id")
    except (ValueError, AttributeError):
        raise RuntimeError(
            f"Render answered HTTP {status} without a readable deployment "
            f"({len(payload)} bytes); inspect Render before retrying"
        ) from None
    if not isinstance(deployment, str) or not re.fullmatch(r"dep-[a-z0-9]+", deployment):
        raise RuntimeError(
            f"Render answered HTTP {status} with no deployment id; inspect Render before retrying"
        )
    return deployment


def describe(error):
    """The kind of a network failure (class and errno), never its text, which can hold the URL."""
    reason = getattr(error, "reason", None)
    inner = reason if isinstance(reason, BaseException) else error
    errno = getattr(inner, "errno", None)
    kind = type(inner).__name__
    return f"{kind}, errno {errno}" if errno is not None else kind


def _post(request, attempts=BUSY_ATTEMPTS, wait=BUSY_WAIT_SECONDS):
    """POST the hook. While a previous deploy is still building Render answers 409 or 429 and
    accepts nothing, so only those answers are retried; any other outcome is final."""
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
                return getattr(response, "status", None), response.read(65537)
        except urllib.error.HTTPError as error:
            if error.code not in BUSY_STATUSES or attempt == attempts:
                raise
            print(f"Render is busy (HTTP {error.code}); retrying in {wait}s", flush=True)
            time.sleep(wait)
    raise AssertionError("unreachable")


def main():
    try:
        deployment = trigger_deploy(
            os.environ.get("RENDER_DEPLOY_HOOK_URL"), os.environ.get("GITHUB_SHA")
        )
    except (ValueError, RuntimeError) as error:
        raise SystemExit(str(error)) from None
    revision = os.environ["GITHUB_SHA"]
    if deployment is None:
        print(f"Render queued tested commit {revision} behind the deploy in progress (HTTP 202)")
    else:
        print(f"Render accepted deployment {deployment} for tested commit {revision}")


if __name__ == "__main__":
    main()
