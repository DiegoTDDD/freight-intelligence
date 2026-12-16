import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "deploy_dashboard", Path(__file__).resolve().parents[1] / "scripts/deploy_dashboard.py"
)
deploy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy)
REVISION = "a" * 40
HOOK = f"https://api.render.com/deploy/{deploy.SERVICE_ID}?key=private-test-key"


def test_only_exact_tested_commit_is_deployed(monkeypatch):
    requests = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self, limit):
            return json.dumps({"deploy": {"id": "dep-test123"}}).encode()

    class Opener:
        def open(self, request, timeout):
            requests.append(request)
            return Response()

    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    assert deploy.trigger_deploy(HOOK, REVISION) == "dep-test123"
    assert f"ref={REVISION}" in requests[0].full_url
    assert requests[0].method == "POST"


@pytest.mark.parametrize(
    "hook",
    [
        None,
        "https://other.example/deploy?key=x",
        HOOK.replace(deploy.SERVICE_ID, "srv-other"),
        HOOK.replace("https:", "http:"),
    ],
)
def test_missing_or_unexpected_service_never_receives_credentials(hook, monkeypatch):
    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: pytest.fail("network"))
    with pytest.raises(ValueError):
        deploy.trigger_deploy(hook, REVISION)


def test_provider_failure_never_exposes_hook_secret(monkeypatch):
    class Opener:
        def open(self, request, timeout):
            raise OSError(request.full_url)

    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    with pytest.raises(RuntimeError) as error:
        deploy.trigger_deploy(HOOK, REVISION)
    assert "private-test-key" not in str(error.value)


def http_error(code):
    return deploy.urllib.error.HTTPError(HOOK, code, "busy", {}, None)


class Accepted:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self, limit):
        return json.dumps({"deploy": {"id": "dep-after1wait"}}).encode()


def test_a_busy_service_is_retried_until_it_accepts(monkeypatch):
    answers = [http_error(409), http_error(429), Accepted()]

    class Opener:
        def open(self, request, timeout):
            answer = answers.pop(0)
            if isinstance(answer, Exception):
                raise answer
            return answer

    waits = []
    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    monkeypatch.setattr(deploy.time, "sleep", waits.append)
    assert deploy.trigger_deploy(HOOK, REVISION) == "dep-after1wait"
    assert waits == [deploy.BUSY_WAIT_SECONDS] * 2


@pytest.mark.parametrize("code", [400, 401, 404, 500])
def test_other_refusals_are_final_and_name_only_the_status(code, monkeypatch):
    calls = []

    class Opener:
        def open(self, request, timeout):
            calls.append(1)
            raise http_error(code)

    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    monkeypatch.setattr(deploy.time, "sleep", lambda s: pytest.fail("no retry"))
    with pytest.raises(RuntimeError, match=f"HTTP {code}") as error:
        deploy.trigger_deploy(HOOK, REVISION)
    assert len(calls) == 1 and "private-test-key" not in str(error.value)


def test_a_service_that_stays_busy_gives_up(monkeypatch):
    class Opener:
        def open(self, request, timeout):
            raise http_error(409)

    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    monkeypatch.setattr(deploy.time, "sleep", lambda s: None)
    with pytest.raises(RuntimeError, match="HTTP 409"):
        deploy.trigger_deploy(HOOK, REVISION)


class Body:
    """A 2xx answer whose body is not a deployment."""

    status = 200

    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self, limit):
        return self.data


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (b"", "HTTP 200 without a readable deployment (0 bytes)"),
        (b"<html>private-test-key</html>", "HTTP 200 without a readable deployment (29 bytes)"),
        (b"[]", "HTTP 200 without a readable deployment (2 bytes)"),
        (json.dumps({"deploy": {}}).encode(), "HTTP 200 with no deployment id"),
    ],
)
def test_an_unreadable_answer_names_status_and_size_only(data, expected, monkeypatch):
    class Opener:
        def open(self, request, timeout):
            return Body(data)

    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    with pytest.raises(RuntimeError) as error:
        deploy.trigger_deploy(HOOK, REVISION)
    assert expected in str(error.value)
    assert "private-test-key" not in str(error.value)


def test_a_network_failure_names_its_kind_not_its_text(monkeypatch):
    class Opener:
        def open(self, request, timeout):
            raise deploy.urllib.error.URLError(ConnectionResetError(104, request.full_url))

    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    with pytest.raises(RuntimeError) as error:
        deploy.trigger_deploy(HOOK, REVISION)
    assert "ConnectionResetError, errno 104" in str(error.value)
    assert "private-test-key" not in str(error.value)


def test_a_deploy_queued_behind_a_running_one_is_accepted(monkeypatch, capsys):
    class Queued(Body):
        status = 202

    class Opener:
        def open(self, request, timeout):
            return Queued(b"11 bytes ok")

    monkeypatch.setattr(deploy.urllib.request, "build_opener", lambda *a: Opener())
    assert deploy.trigger_deploy(HOOK, REVISION) is None
    monkeypatch.setenv("RENDER_DEPLOY_HOOK_URL", HOOK)
    monkeypatch.setenv("GITHUB_SHA", REVISION)
    deploy.main()
    assert "queued tested commit" in capsys.readouterr().out
