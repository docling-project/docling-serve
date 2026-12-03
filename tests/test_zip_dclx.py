"""The zip result carries the .dclx archive, which the web UI relies on."""

import io
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient

from docling_serve.app import create_app
from docling_serve.settings import docling_serve_settings


def test_zip_target_contains_dclx() -> None:
    headers = {}
    if docling_serve_settings.api_key:
        headers["X-Api-Key"] = docling_serve_settings.api_key
    file_path = Path(__file__).parent / "2206.01062v1.pdf"

    with TestClient(create_app()) as client, file_path.open("rb") as pdf:
        response = client.post(
            "/v1/convert/file",
            headers=headers,
            files={"files": (file_path.name, pdf, "application/pdf")},
            data={
                "to_formats": ["md", "dclx"],
                "target_type": "zip",
                "do_ocr": "false",
                "page_range": ["1", "1"],
            },
        )

    assert response.status_code == 200, response.text
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        dclx_names = [name for name in archive.namelist() if name.endswith(".dclx")]
        assert dclx_names, f"No .dclx in {archive.namelist()}"
        # The .dclx is itself a zip package.
        with zipfile.ZipFile(io.BytesIO(archive.read(dclx_names[0]))) as dclx:
            assert dclx.namelist()
