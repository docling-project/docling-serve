"""Extraction on the local and RQ engines.

The local test runs the real local orchestrator behind the HTTP endpoint. Only
docling's ``DocumentExtractor`` is replaced, so no model is downloaded or run.
"""

import asyncio
import base64
from pathlib import PurePath
from types import SimpleNamespace

from httpx import ASGITransport, AsyncClient

from docling.datamodel.base_models import ConversionStatus
from docling.datamodel.extraction import DocumentScope, ExtractionItem
from docling_jobkit.convert import extraction_manager
from docling_jobkit.convert.extraction_manager import DocumentExtractionManagerConfig
from docling_jobkit.convert.manager import DoclingConverterManager
from docling_jobkit.orchestrators.local.orchestrator import (
    LocalOrchestrator,
    LocalOrchestratorConfig,
)

from docling_serve import __main__ as cli
from docling_serve.app import create_app
from docling_serve.orchestrator_factory import _build_cm_config, get_async_orchestrator
from docling_serve.settings import AsyncEngine, docling_serve_settings

SCHEMA = {"type": "object", "properties": {"total": {"type": "number"}}}


class _FakeExtractor:
    """Stands in for docling's DocumentExtractor: one result per source."""

    calls: list[dict] = []

    def __init__(self, **kwargs):
        del kwargs

    def extract_all(self, sources, **kwargs):
        _FakeExtractor.calls.append(kwargs)
        for source in sources:
            yield SimpleNamespace(
                input=SimpleNamespace(file=PurePath(source.name), format=None),
                status=ConversionStatus.SUCCESS,
                errors=[],
                items=[
                    ExtractionItem(scope=DocumentScope(), extracted_data={"total": 42})
                ],
            )


async def test_local_engine_runs_extraction_end_to_end(monkeypatch):
    _FakeExtractor.calls = []
    monkeypatch.setattr(extraction_manager, "DocumentExtractor", _FakeExtractor)
    monkeypatch.setattr(docling_serve_settings, "eng_kind", AsyncEngine.LOCAL)
    monkeypatch.setattr(docling_serve_settings, "api_key", "")
    monkeypatch.setattr(docling_serve_settings, "max_num_pages", 7)
    orchestrator = LocalOrchestrator(
        config=LocalOrchestratorConfig(num_workers=1),
        converter_manager=DoclingConverterManager(_build_cm_config()),
    )
    queue_task = asyncio.create_task(orchestrator.process_queue())
    app = create_app()
    app.dependency_overrides[get_async_orchestrator] = lambda: orchestrator
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.post(
                "/v1/extract/source/async",
                json={
                    "extraction_spec": {"json_schema": SCHEMA},
                    "sources": [
                        {
                            "kind": "file",
                            "filename": "invoice.pdf",
                            "base64_string": base64.b64encode(b"%PDF").decode(),
                        }
                    ],
                },
            )
            assert response.status_code == 200, response.text
            task_id = response.json()["task_id"]
            for _ in range(300):
                status = await client.get(f"/v1/status/poll/{task_id}")
                if status.json()["task_status"] in ("success", "failure"):
                    break
                await asyncio.sleep(0.1)
            assert status.json()["task_status"] == "success", status.text
            result = await client.get(f"/v1/result/{task_id}")
    finally:
        queue_task.cancel()

    assert result.status_code == 200, result.text
    documents = result.json()["documents"]
    assert [(d["filename"], d["status"]) for d in documents] == [
        ("invoice.pdf", "success")
    ]
    assert documents[0]["items"][0]["extracted_data"] == {"total": 42}
    # The server setting reaches the model call on the local engine.
    assert _FakeExtractor.calls[0]["max_num_pages"] == 7


def test_rq_worker_gets_the_same_extraction_config(monkeypatch):
    monkeypatch.setattr(docling_serve_settings, "default_extraction_preset", "lift")
    monkeypatch.setattr(
        docling_serve_settings, "allowed_extraction_presets", ["lift", "nuextract_2b"]
    )
    monkeypatch.setattr(docling_serve_settings, "allowed_extraction_formats", ["pdf"])
    monkeypatch.setattr(docling_serve_settings, "max_file_size", 1234)
    monkeypatch.setattr(
        docling_serve_settings, "strip_extraction_schema_annotations", True
    )
    captured = {}

    class _Worker:
        name = "worker"

        def __init__(self, *args, cm_config, **kwargs):
            del args, kwargs
            captured["cm_config"] = cm_config

        def work(self):
            pass

    # No Redis: the worker is not started, only its configuration is read.
    monkeypatch.setattr(
        "docling_jobkit.orchestrators.rq.orchestrator.RQOrchestrator.make_rq_queue",
        staticmethod(lambda config: (None, None)),
    )
    monkeypatch.setattr(
        "docling_serve.rq_worker_instrumented.InstrumentedRQWorker", _Worker
    )
    monkeypatch.setattr(cli, "setup_rq_worker_metrics", lambda **kwargs: None)

    cli.rq_worker()

    rq_config = DocumentExtractionManagerConfig.from_converter_config(
        captured["cm_config"]
    )
    assert rq_config == DocumentExtractionManagerConfig.from_converter_config(
        _build_cm_config()
    )
    assert rq_config.default_extraction_preset == "lift"
    assert rq_config.allowed_formats is not None
    assert [f.value for f in rq_config.allowed_formats] == ["pdf"]
    assert rq_config.max_file_size == 1234
    assert rq_config.strip_extraction_schema_annotations is True
