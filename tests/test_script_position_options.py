"""Script-position and markdown-fallback options must survive the multipart/form-data path."""

from typing import Annotated

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from docling.datamodel.service.options import ConvertDocumentsOptions

from docling_serve.helper_functions import FormDepends


@pytest.fixture(scope="module")
def form_app() -> FastAPI:
    app = FastAPI()

    @app.post("/options")
    async def read_options(
        options: Annotated[
            ConvertDocumentsOptions, FormDepends(ConvertDocumentsOptions)
        ],
    ):
        return {
            "do_pdf_script_position": options.do_pdf_script_position,
            "md_formatting_fallback_mode": options.md_formatting_fallback_mode,
        }

    return app


@pytest.fixture(scope="module")
def client(form_app: FastAPI) -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=form_app), base_url="http://app.io")


@pytest.mark.asyncio
async def test_defaults_keep_current_behaviour(client: AsyncClient):
    response = await client.post("/options", data={"to_formats": ["md"]})

    assert response.status_code == 200
    assert response.json() == {
        "do_pdf_script_position": False,
        "md_formatting_fallback_mode": "none",
    }


@pytest.mark.asyncio
async def test_options_survive_form_round_trip(client: AsyncClient):
    response = await client.post(
        "/options",
        data={
            "to_formats": ["md"],
            "do_pdf_script_position": "true",
            "md_formatting_fallback_mode": "html",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "do_pdf_script_position": True,
        "md_formatting_fallback_mode": "html",
    }


@pytest.mark.asyncio
async def test_unknown_fallback_mode_is_rejected(client: AsyncClient):
    response = await client.post(
        "/options",
        data={"to_formats": ["md"], "md_formatting_fallback_mode": "latex"},
    )

    assert response.status_code == 422
