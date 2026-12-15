# SPDX-License-Identifier: MIT

"""ROCm runtime OS packages must be installed conditionally on CentOS Stream 10.

PyTorch ROCm + Triton wheels require `libgomp` (OpenMP runtime for torch),
`gcc` (C compiler), and `python3.14-devel` (`Python.h` for Triton's AMD
`HIPUtils` JIT extension). Keep these packages out of `os-packages.txt` so
CPU and CUDA images remain minimal, and install them in `Containerfile`
only when `UV_SYNC_EXTRA_ARGS` selects a ROCm group.
"""

from pathlib import Path

ROOT = Path(__file__).parent.parent
OS_PACKAGES = ROOT / "os-packages.txt"
OS_PACKAGES_ROCM = ROOT / "os-packages-rocm.txt"
CONTAINERFILE = ROOT / "Containerfile"

REQUIRED_ROCM_OS_PACKAGES = {"libgomp", "gcc", "python3.14-devel"}
HEAVY_COMPILER_PACKAGES = {"gcc", "python3.14-devel"}


def _read_packages(path: Path) -> set[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return {line.strip() for line in lines if line.strip() and not line.startswith("#")}


def test_rocm_os_packages_present_and_isolated() -> None:
    rocm_packages = _read_packages(OS_PACKAGES_ROCM)
    base_packages = _read_packages(OS_PACKAGES)

    assert REQUIRED_ROCM_OS_PACKAGES <= rocm_packages
    assert not (base_packages & HEAVY_COMPILER_PACKAGES), (
        "Heavy compiler/header packages must stay in os-packages-rocm.txt, "
        "not os-packages.txt, so non-ROCm images remain minimal."
    )


def test_containerfile_installs_rocm_os_packages_conditionally() -> None:
    text = CONTAINERFILE.read_text(encoding="utf-8")
    assert "source=os-packages-rocm.txt" in text
    assert "*rocm*)" in text
    docling_base_section = text.split("FROM ${BASE_IMAGE} AS docling-base", 1)[1].split(
        "FROM ${UV_IMAGE} AS uv_stage", 1
    )[0]
    assert "ARG UV_SYNC_EXTRA_ARGS" in docling_base_section
