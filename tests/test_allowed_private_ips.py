"""DOCLING_SERVE_ALLOWED_PRIVATE_IPS lets HTTP sources reach private addresses.

docling-core refuses HTTP sources on addresses that are not globally routable
unless they are in its ``allowed_private_ips``. The docling-serve setting adds
entries to that list at startup.
"""

import functools
import http.server
import logging
import threading

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from docling_core.utils.settings import settings as docling_core_settings

from docling_serve.private_ips import apply_allowed_private_ips
from docling_serve.settings import DoclingServeSettings, docling_serve_settings


@pytest.fixture(autouse=True)
def _empty_core_allowlist(monkeypatch):
    """Start every test from an empty docling-core allowlist, restored after."""
    monkeypatch.setattr(docling_core_settings, "allowed_private_ips", [])


# --- settings parsing ---------------------------------------------------------


def test_unset_by_default(monkeypatch):
    monkeypatch.delenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", raising=False)
    assert DoclingServeSettings().allowed_private_ips is None


def test_parses_comma_separated(monkeypatch):
    monkeypatch.setenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", "172.28.0.0/16, 10.0.0.5")
    assert DoclingServeSettings().allowed_private_ips == [
        "172.28.0.0/16",
        "10.0.0.5/32",
    ]


def test_parses_json_array(monkeypatch):
    monkeypatch.setenv(
        "DOCLING_SERVE_ALLOWED_PRIVATE_IPS", '["192.168.1.0/24", "FD12:3456::1"]'
    )
    assert DoclingServeSettings().allowed_private_ips == [
        "192.168.1.0/24",
        "fd12:3456::1/128",
    ]


@pytest.mark.parametrize("bad_entry", ["10.0.0.0/33", "300.1.2.3", "minio:9000"])
def test_rejects_entry_that_is_not_an_ip_or_cidr(monkeypatch, bad_entry):
    monkeypatch.setenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", f"10.0.0.0/8,{bad_entry}")
    with pytest.raises(ValidationError, match=bad_entry):
        DoclingServeSettings()


def test_hostname_error_points_to_the_workaround(monkeypatch):
    monkeypatch.setenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", "minio")
    with pytest.raises(ValidationError) as excinfo:
        DoclingServeSettings()
    message = str(excinfo.value)
    assert "'minio'" in message
    assert "hostnames are not supported" in message
    assert "HTTP sources on private networks" in message


def test_rejects_range_with_host_bits_set(monkeypatch):
    monkeypatch.setenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", "172.28.5.0/16")
    with pytest.raises(ValidationError) as excinfo:
        DoclingServeSettings()
    message = str(excinfo.value)
    assert "host bits set" in message
    assert "'172.28.0.0/16'" in message
    assert "'172.28.5.0'" in message


# --- applying to docling-core -------------------------------------------------


def test_none_leaves_core_allowlist_untouched():
    docling_core_settings.allowed_private_ips = ["10.0.0.5"]
    assert apply_allowed_private_ips(None) == ["10.0.0.5"]
    assert docling_core_settings.allowed_private_ips == ["10.0.0.5"]


def test_adds_to_core_allowlist_once():
    docling_core_settings.allowed_private_ips = ["10.0.0.5"]

    apply_allowed_private_ips(["172.28.0.0/16", "10.0.0.5/32"])
    apply_allowed_private_ips(["172.28.0.0/16", "10.0.0.5/32"])

    assert docling_core_settings.allowed_private_ips == ["10.0.0.5", "172.28.0.0/16"]


def test_logs_allowlist_at_info(caplog):
    with caplog.at_level(logging.INFO, logger="docling_serve.private_ips"):
        apply_allowed_private_ips(["172.28.0.0/16"])
    [record] = caplog.records
    assert record.levelno == logging.INFO
    assert "172.28.0.0/16" in record.getMessage()


@pytest.mark.parametrize(
    ("entry", "kinds"),
    [
        ("127.0.0.1", "loopback"),
        ("::1", "loopback"),
        ("0.0.0.0", "unspecified"),
        ("::", "unspecified"),
        ("169.254.169.254", "link-local"),
        ("fd00:ec2::254", "cloud metadata service"),
        ("fd00::/8", "cloud metadata service"),
        ("100.64.0.0/10", "cloud metadata service"),
        ("192.0.0.192", "cloud metadata service"),
    ],
)
def test_warns_about_sensitive_ranges(caplog, entry, kinds):
    with caplog.at_level(logging.WARNING, logger="docling_serve.private_ips"):
        apply_allowed_private_ips([entry])
    [record] = caplog.records
    assert record.levelno == logging.WARNING
    assert "includes" in record.getMessage()
    assert kinds in record.getMessage()


@pytest.mark.parametrize("entry", ["0.0.0.0/0", "::/0"])
def test_warns_that_whole_address_space_disables_the_check(caplog, entry):
    with caplog.at_level(logging.WARNING, logger="docling_serve.private_ips"):
        apply_allowed_private_ips([entry])
    [record] = caplog.records
    assert "turns off the private-address check" in record.getMessage()


@pytest.mark.parametrize(
    "entry", ["10.0.0.0/8", "172.28.0.0/16", "fd12:3456:789a::/48"]
)
def test_no_sensitive_warning_for_private_networks(caplog, entry):
    with caplog.at_level(logging.WARNING, logger="docling_serve.private_ips"):
        apply_allowed_private_ips([entry])
    assert caplog.records == []


# --- end to end ---------------------------------------------------------------


@pytest.fixture
def loopback_markdown_url(tmp_path):
    """A Markdown document served on 127.0.0.1, a non-public address."""
    (tmp_path / "doc.md").write_text("# Private document\n\nServed on loopback.\n")
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(tmp_path)
    )
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/doc.md"
    server.shutdown()
    thread.join()


@pytest.fixture
def fresh_orchestrator():
    """Give each app its own orchestrator: a cached one is bound to the event
    loop of the app that created it."""
    from docling_serve.orchestrator_factory import get_async_orchestrator

    get_async_orchestrator.cache_clear()
    yield
    get_async_orchestrator.cache_clear()


def _convert(url: str) -> dict:
    from docling_serve.app import create_app

    with TestClient(create_app()) as client:
        response = client.post(
            "/v1/convert/source",
            json={
                "sources": [{"kind": "http", "url": url}],
                "options": {"from_formats": ["md"], "to_formats": ["md"]},
            },
        )
    assert response.status_code == 200, response.text
    return response.json()


def test_private_source_is_refused_by_default(
    monkeypatch, loopback_markdown_url, fresh_orchestrator
):
    monkeypatch.setattr(docling_serve_settings, "allowed_private_ips", None)

    body = _convert(loopback_markdown_url)

    assert body["status"] == "failure"
    assert "URL is not allowed" in body["errors"][0]["error_message"]


def test_private_source_is_fetched_when_allowed(
    monkeypatch, loopback_markdown_url, fresh_orchestrator
):
    monkeypatch.setattr(docling_serve_settings, "allowed_private_ips", ["127.0.0.1"])

    body = _convert(loopback_markdown_url)

    assert body["status"] == "success", body["errors"]
    assert "Private document" in body["document"]["md_content"]
