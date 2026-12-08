<p align="center">
  <a href="https://github.com/docling-project/docling-serve">
    <img loading="lazy" alt="Docling" src="https://github.com/docling-project/docling-serve/raw/main/docs/assets/docling-serve-pic.png" width="30%"/>
  </a>
</p>

# Docling Serve

Running [Docling](https://github.com/docling-project/docling) as an API service.

📚 [Docling Serve documentation](./docs/README.md)

- Learning how to [configure the webserver](./docs/configuration.md)
- Get to know all [runtime options](./docs/usage.md) of the API
- Explore useful [deployment examples](./docs/deployment.md)
- And more

> [!NOTE]
> **Migration to the `v1` API.** Docling Serve now has a stable v1 API. Read more on the [migration to v1](./docs/v1_migration.md).

## Getting started

Install the `docling-serve` package and run the server.

```bash
# Using the python package
pip install docling-serve
docling-serve run --enable-ui

# Using container images, e.g. with Podman
podman run -p 5001:5001 -e DOCLING_SERVE_ENABLE_UI=1 quay.io/docling-project/docling-serve
```

The server is available at

- API <http://127.0.0.1:5001>
- API documentation <http://127.0.0.1:5001/docs>
- UI playground <http://127.0.0.1:5001/ui>

![API documentation](img/fastapi-ui.png)

Try it out with a simple conversion:

```bash
curl -X 'POST' \
  'http://localhost:5001/v1/convert/source' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "sources": [{"kind": "http", "url": "https://arxiv.org/pdf/2501.17887"}]
  }'
```

### Structured extraction

Ray deployments accept `POST /v1/extract/source/async` with an explicit
extraction spec. For example:

```json
{
  "extraction_spec": {
    "json_schema": {
      "type": "object",
      "properties": {"total": {"type": "number"}},
      "required": ["total"]
    },
    "instructions": "Use the gross total."
  },
  "options": {
    "extraction_preset": "nuextract_2b",
    "extraction_output_mode": "prompt_only"
  },
  "sources": [{"kind": "http", "url": "https://example.com/invoice.pdf"}],
  "target": {"kind": "inbody"}
}
```

`extraction_spec.json_schema` is the validation contract and, by default, the
source of the model input. `extraction_spec.native_template` overrides the model
input for NuExtract presets only; it is disabled unless the operator sets
`DOCLING_SERVE_ALLOW_EXTRACTION_NATIVE_TEMPLATE=true`. The outer `target` selects
the result destination. Lift requires `json_schema`.
`extraction_output_mode: "schema_constrained"` additionally requires an
operator-authorized vLLM API configuration and a supported `json_schema`.
`raw_text` is returned only for failed items unless
`options.extraction_raw_text` is `always`. Model, engine, channel and target
compatibility are checked before enqueue. Local and RQ extraction return 501.

Poll `/v1/status/poll/{task_id}`, then fetch `/v1/result/{task_id}` with the same
tenant header. In-body documents contain original `source_index`, expanded
`source_uri`, filename, status, errors and `items`. Each item has an absolute page
or document `scope`, extracted JSON, raw answer, validation status and inference
metadata. This unreleased service contract replaces bare `options.template` and
document `pages`; use tagged guidance and `document.items`/`item.scope`.

Before a release, raise Docling and Jobkit minimum versions to their first
published releases containing this contract. Source-checkout validation is not
a substitute for that release dependency update.

### Container Images

The following container images are available for running **Docling Serve** with different hardware and PyTorch configurations:

#### 📦 Distributed Images

| Image | Description | Architectures | Size |
|-------|-------------|----------------|------|
| [`ghcr.io/docling-project/docling-serve`](https://github.com/docling-project/docling-serve/pkgs/container/docling-serve) <br> [`quay.io/docling-project/docling-serve`](https://quay.io/repository/docling-project/docling-serve) | Base image with all packages installed from the official PyPI index. | `linux/amd64`, `linux/arm64` | 4.4 GB (arm64) <br> 8.7 GB (amd64) |
| [`ghcr.io/docling-project/docling-serve-cpu`](https://github.com/docling-project/docling-serve/pkgs/container/docling-serve-cpu) <br> [`quay.io/docling-project/docling-serve-cpu`](https://quay.io/repository/docling-project/docling-serve-cpu) | CPU-only variant, using `torch` from the PyTorch CPU index. | `linux/amd64`, `linux/arm64` | 4.4 GB |
| [`ghcr.io/docling-project/docling-serve-cu13`](https://github.com/docling-project/docling-serve/pkgs/container/docling-serve-cu13) <br> [`quay.io/docling-project/docling-serve-cu13`](https://quay.io/repository/docling-project/docling-serve-cu13) | CUDA 13.x image. Floating name that always points to the CUDA 13 build we currently ship (today: CUDA 13.2). Runs on any NVIDIA driver `>=580`. | `linux/amd64`, `linux/arm64` | TBD |
| [`ghcr.io/docling-project/docling-serve-cu132`](https://github.com/docling-project/docling-serve/pkgs/container/docling-serve-cu132) <br> [`quay.io/docling-project/docling-serve-cu132`](https://quay.io/repository/docling-project/docling-serve-cu132) | CUDA 13.2 build with `torch` from the PyTorch cu132 index. Same image as `docling-serve-cu13`, pinned to the exact CUDA version. | `linux/amd64`, `linux/arm64` | TBD |

We publish only the CUDA version that PyTorch marks as **stable** for its current release. All CUDA 13.x versions run on the same drivers (`>=580`, via CUDA minor version compatibility), so moving to a newer 13.x minor version requires no driver change.

> [!IMPORTANT]
> **CUDA Image Tagging Policy**
>
> CUDA images follow PyTorch's CUDA support lifecycle and are tagged differently from base images:
>
> - **Base images** (`docling-serve`, `docling-serve-cpu`): tagged with `latest`, `main` and release versions.
> - **CUDA images** (`docling-serve-cu13`, `docling-serve-cu132`): tagged **only** with release versions (e.g. `v1.42.0`) and `main`. There is **no `latest` tag**.
>
> **Which name should I use?**
>
> - `docling-serve-cu13`: follows the stable CUDA 13.x minor version across docling-serve releases. Recommended for most users.
> - `docling-serve-cu132`: pins the exact CUDA minor version. Once PyTorch moves to a newer CUDA, this name stops receiving new releases and a new `-cuXYZ` name takes its place.
>
> **Why no `latest`?** When a CUDA line is retired (for example, when CUDA 14 replaces CUDA 13), its images stop receiving updates. Without a `latest` tag, a deployment cannot keep pulling a retired image without noticing. Always use an explicit version tag:
>
> ```bash
> # ✅ Recommended: explicit version
> docker pull quay.io/docling-project/docling-serve-cu13:v1.42.0
>
> # ❌ Not available for CUDA images
> docker pull quay.io/docling-project/docling-serve-cu13:latest
> ```
>
> **Retired CUDA images:** `docling-serve-cu124`, `-cu126`, `-cu128` and `-cu130` are no longer built. Their existing version tags remain available, but they will not receive new releases.

#### 🚫 Not Distributed

An image for AMD ROCm 6.3 (`docling-serve-rocm`) and ROCm 10.1 (`docling-serve-rocm101-gfx1151`) are supported but **not published** due to their large size (around 10 GB for ROCm 10.1).

To build them locally:

```bash
git clone --branch main https://github.com/docling-project/docling-serve.git
cd docling-serve/

# Build for ROCm 6.3
make docling-serve-rocm-image

# Build for ROCm 10.1 (AMD Strix Halo gfx1151)
make docling-serve-rocm101-gfx1151-image
```

For deployment using Docker Compose, see [docs/deployment.md](docs/deployment.md).

Coming soon: `docling-serve-slim` images will reduce the size by skipping the model weights download.

### Demonstration UI

An easy to use UI is available at the `/ui` endpoint.

![Input controllers in the UI](img/ui-input.png)

![Output visualization in the UI](img/ui-output.png)

## Get help and support

Please feel free to connect with us using the [discussion section](https://github.com/docling-project/docling/discussions).

## Contributing

Please read [Contributing to Docling Serve](https://github.com/docling-project/docling-serve/blob/main/CONTRIBUTING.md) for details.

## References

If you use Docling in your projects, please consider citing the following:

```bib
@techreport{Docling,
  author = {Docling Contributors},
  month = {1},
  title = {Docling: An Efficient Open-Source Toolkit for AI-driven Document Conversion},
  url = {https://arxiv.org/abs/2501.17887},
  eprint = {2501.17887},
  doi = {10.48550/arXiv.2501.17887},
  version = {2.0.0},
  year = {2025}
}
```

## License

The Docling Serve codebase is under MIT license.

## IBM ❤️ Open Source AI

Docling has been brought to you by IBM.
