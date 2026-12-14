# SPDX-License-Identifier: MIT

"""The container images must ship a fallback font for docling-parse.

docling-parse draws the PDF standard-14 fonts (Helvetica, Times, Courier, ...)
from a system font when the PDF does not embed them. The CentOS Stream 10
minimal base image has no fonts, so `os-packages.txt` must install one of the
fonts that docling-parse looks for under `/usr/share/fonts`.
"""

from pathlib import Path

OS_PACKAGES = Path(__file__).parent.parent / "os-packages.txt"

# RPM package -> font file it installs, for paths in docling-parse's fallback list.
FALLBACK_FONT_PACKAGES = {
    "dejavu-sans-fonts": "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
}


def _packages() -> set[str]:
    lines = OS_PACKAGES.read_text(encoding="utf-8").splitlines()
    return {line.strip() for line in lines if line.strip() and not line.startswith("#")}


def test_os_packages_install_a_fallback_font() -> None:
    packages = _packages()
    assert packages & FALLBACK_FONT_PACKAGES.keys(), (
        "os-packages.txt installs no fallback font; PDFs with non-embedded "
        "standard-14 fonts render as empty boxes in the container image "
        "(see https://github.com/docling-project/docling-serve/issues/832)"
    )
