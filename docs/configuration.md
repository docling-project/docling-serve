# Configuration

The `docling-serve` executable allows to configure the server via command line
options as well as environment variables.
Configurations are divided between the settings used for the `uvicorn` asgi
server and the actual app-specific configurations.

 > [!WARNING]
> When the server is running with `reload` or with multiple `workers`, uvicorn
> will spawn multiple subprocesses. This invalidates all the values configured
> via the CLI command line options. Please use environment variables in this
> type of deployments.

## Webserver configuration

The following table shows the options which are propagated directly to the
`uvicorn` webserver runtime.

| CLI option | ENV | Default | Description |
| -----------|-----|---------|-------------|
| `--host` | `UVICORN_HOST` | `0.0.0.0` for `run`, `localhost` for `dev` | THe host to serve on. |
| `--port` | `UVICORN_PORT` | `5001` | The port to serve on. |
| `--reload` | `UVICORN_RELOAD` | `false` for `run`, `true` for `dev` | Enable auto-reload of the server when (code) files change. |
| `--workers` | `UVICORN_WORKERS` | `1` | Use multiple worker processes. With the local engine, tasks are per worker, so async task requests may return 404: use 1 worker or the RQ engine. |
| `--root-path` | `UVICORN_ROOT_PATH` | `""` | The root path is used to tell your app that it is being served to the outside world with some |
| `--proxy-headers` | `UVICORN_PROXY_HEADERS` | `true` | Enable/Disable X-Forwarded-Proto, X-Forwarded-For, X-Forwarded-Port to populate remote address info. |
| `--timeout-keep-alive` | `UVICORN_TIMEOUT_KEEP_ALIVE` | `60` | Timeout for the server response. |
| `--ssl-certfile` | `UVICORN_SSL_CERTFILE` |  | SSL certificate file. |
| `--ssl-keyfile` | `UVICORN_SSL_KEYFILE` |  | SSL key file. |
| `--ssl-keyfile-password` | `UVICORN_SSL_KEYFILE_PASSWORD` |  | SSL keyfile password. |

## Docling Serve configuration

THe following table describes the options to configure the Docling Serve app.

| CLI option | ENV | Default | Description |
| -----------|-----|---------|-------------|
| `-v, --verbose` | `DOCLING_SERVE_LOG_LEVEL` | `WARNING` | Set the verbosity level. CLI: `-v` for INFO, `-vv` for DEBUG. ENV: `WARNING`, `INFO`, or `DEBUG` (case-insensitive). CLI flag takes precedence over ENV. |
|  | `DOCLING_SERVE_LOG_FORMAT` | `text` | Log output format. Options: `text` (colored console logs) or `json` (structured JSON logs). JSON format is recommended for production deployments and log aggregation systems. |
|  | `DOCLING_SERVE_LOG_HEADER_PREFIX` | `X-Docling-Log-` | Prefix for HTTP request headers that should be propagated to logs. Headers matching this prefix (case-insensitive) will be extracted and included as structured fields in all logs during the request lifecycle. Example: `X-Docling-Log-RequestID` becomes `RequestID` in logs. An empty value disables header propagation. `Authorization`, `Proxy-Authorization`, `Cookie`, `Set-Cookie` and `X-Api-Key` are never propagated. |
| `--artifacts-path` | `DOCLING_SERVE_ARTIFACTS_PATH` | unset | If set to a valid directory, the model weights will be loaded from this path |
|  | `DOCLING_SERVE_STATIC_PATH` | unset | If set to a valid directory, the static assets for the docs and UI will be loaded from this path |
|  | `DOCLING_SERVE_SCRATCH_PATH` |  | If set, this directory will be used as scratch workspace, e.g. storing the results before they get requested. If unset, a temporary created is created for this purpose. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_ENABLED` | `false` | Enable server-managed artifact storage for `PresignedUrlTarget`. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_BACKEND` | `s3` | Managed artifact-storage backend: `s3` or `azure`. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_ENDPOINT` |  | S3 endpoint without protocol. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_REGION` | unset | AWS region of the S3 bucket, e.g. `us-east-2`. Required for correctly signed requests (including presigned URLs) against real AWS S3 buckets outside `us-east-1`. Not required for S3-compatible services (e.g. IBM COS, MinIO) that ignore region. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_VERIFY_SSL` | `true` | Whether the S3 artifact-storage connection verifies TLS certificates. Set this to `false` for local HTTP or self-signed MinIO setups. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_BUCKET` |  | S3 bucket for managed artifacts. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_ACCESS_KEY` |  | S3 access key. Leave both S3 keys empty to use the default AWS credential chain of the server, for example web identity or an instance role. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_SECRET_KEY` |  | S3 secret key. Set it together with the access key, or leave both empty. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_KEY_PREFIX` | `converted/` | S3 object-key prefix for managed artifacts. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_AZURE_CONNECTION_STRING` |  | Azure Storage connection string. It must contain `AccountName` and `AccountKey`; managed identity, SAS-only connection strings, and `UseDevelopmentStorage=true` are not supported for managed artifacts. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_AZURE_CONTAINER` |  | Azure Blob container for managed artifacts. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_AZURE_ACCOUNT_NAME` |  | Azure Storage account name. It must match `AccountName` in the connection string. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_AZURE_BLOB_PREFIX` | `converted/` | Azure blob-name prefix for managed artifacts. |
|  | `DOCLING_SERVE_ARTIFACT_STORAGE_PRESIGN_TTL_SECONDS` | `3600` | Lifetime of returned S3 presigned URLs or Azure Blob SAS URLs. Valid range: 60–604800 seconds. S3 URLs that are signed with temporary credentials can stop earlier. See [S3 URL lifetime with temporary credentials](#s3-url-lifetime-with-temporary-credentials). |
| `--enable-ui` | `DOCLING_SERVE_ENABLE_UI` | `false` | Serve the web UI at `/ui` (and redirect `/` to it). See [Web UI](#web-ui). |
|  | `DOCLING_SERVE_ENABLE_API_DOCS` | `true` | Serve the API reference pages (`/openapi.json`, `/swagger`, `/docs`, `/docs/oauth2-redirect`, `/scalar`). These routes need no API key; disable them on deployments where the schema must not be readable by anonymous clients. |
|  | `DOCLING_SERVE_ENABLE_CAPABILITIES_ENDPOINT` | `true` | Serve `/v1/capabilities`, the public description of the presets, targets and limits this deployment accepts. It needs no API key and lists custom presets by id only, never their configuration. |
|  | `DOCLING_SERVE_ENABLE_MANAGEMENT_ENDPOINTS` | `false` | If enabled, the `/v1/memory` endpoints will provide memory statistics, otherwise it will return a forbidden 403 error. |
|  | `DOCLING_SERVE_SHOW_VERSION_INFO` | `true` | If enabled, the `/version` endpoint will provide the Docling package versions, otherwise it will return a forbidden 403 error. |
|  | `DOCLING_SERVE_DEBUG_ERROR_DETAILS` | `false` | If enabled, raw internal exception detail is returned for debugging. When `false`, infrastructure-origin error details are sanitized in public HTTP/task surfaces. |
|  | `DOCLING_SERVE_ENABLE_REMOTE_SERVICES` | `false` | Allow pipeline components making remote connections. For example, this is needed when using a vision-language model via APIs. |
|  | `DOCLING_SERVE_ALLOW_EXTERNAL_PLUGINS` | `false` | Allow registered third-party plugins. Connector packages must be installed in every API and worker process. |
|  | `DOCLING_SERVE_ALLOW_SERVER_IDENTITY_FOR_TASKS` | `false` | **Security risk.** Allow request sources and targets without their own credentials to use the identity of the server. See [Server identity](#server-identity). |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_VLM_CONFIG` | `false` | Allow users to specify a fully custom VLM pipeline configuration (`vlm_pipeline_custom_config`, or the deprecated `vlm_pipeline_model_local` and `vlm_pipeline_model_api`). When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_PICTURE_DESCRIPTION_CONFIG` | `false` | Allow users to specify a fully custom picture description configuration (`picture_description_custom_config`, or the deprecated `picture_description_local` and `picture_description_api`). When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_CODE_FORMULA_CONFIG` | `false` | Allow users to specify a fully custom code/formula configuration. When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_CHART_EXTRACTION_CONFIG` | `false` | Allow users to specify a fully custom chart extraction configuration (`chart_extraction_custom_config`). When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_TABLE_STRUCTURE_CONFIG` | `false` | Allow users to specify a fully custom table structure configuration (`table_structure_custom_config`). When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_LAYOUT_CONFIG` | `false` | Allow users to specify a fully custom layout configuration (`layout_custom_config`). When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_PICTURE_CLASSIFICATION_CONFIG` | `false` | Allow users to specify a fully custom picture classification configuration (`picture_classification_custom_config`). When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_ALLOW_CUSTOM_OCR_CONFIG` | `false` | Allow users to specify a fully custom OCR configuration (`ocr_custom_config`). When `false`, only presets are accepted. |
|  | `DOCLING_SERVE_SINGLE_USE_RESULTS` | `true` | If true, results can be accessed only once. If false, the results accumulate in the scratch directory. |
|  | `DOCLING_SERVE_RESULT_REMOVAL_DELAY` | `300` | When `DOCLING_SERVE_SINGLE_USE_RESULTS` is active, this is the delay before results are removed from the task registry. |
|  | `DOCLING_SERVE_MAX_DOCUMENT_TIMEOUT` | `604800` (7 days) | The maximum time for processing a document. |
|  | `DOCLING_SERVE_MAX_NUM_PAGES` |  | The maximum number of pages for a document to be processed. |
|  | `DOCLING_SERVE_MAX_FILE_SIZE` |  | The maximum file size for a document to be processed. |
|  | `DOCLING_SERVE_MAX_SOURCES_PER_REQUEST` | `3` | The maximum number of sources in a single conversion request, or files in a single upload. Requests with more are rejected with 422. |
|  | `DOCLING_SERVE_ALLOWED_IMAGE_EXPORT_MODES` | `null` (all modes allowed) | List of `image_export_mode` values a request may use, out of `placeholder`, `referenced` and `embedded`. Accepts a JSON array or comma-separated string. Other values are rejected with 422. |
|  | `DOCLING_SERVE_MAX_IMAGES_SCALE` | `2.0` | The maximum `images_scale` a request may set. Requests with a larger value are rejected with 422. |
|  | `DOCLING_SERVE_ENABLE_CALLBACKS` | `true` | Accept `callbacks` in conversion and chunking requests. Callbacks make the server send HTTP requests to URLs chosen by the client; set to `false` if you do not use them. Requests that include callbacks are then rejected with 422. See [SECURITY.md](../.github/SECURITY.md#threat-model). |
|  | `DOCLING_SERVE_MAX_CALLBACKS_PER_REQUEST` | `5` | The maximum number of callbacks a single request may register. Requests with more are rejected with 422. |
|  | `DOCLING_SERVE_ALLOWED_SOURCE_TYPES` | `null` (built-in API sources) | List of allowed batch source kinds. Accepts a JSON array or comma-separated string. Registered plugin sources require explicit inclusion; `local_path` is never available remotely. |
|  | `DOCLING_SERVE_ALLOWED_TARGET_TYPES` | `null` (built-in API targets) | List of allowed target kinds. Accepts a JSON array or comma-separated string. Registered plugin targets require explicit inclusion and artifact result mode; `local_path` is never available remotely. |
|  | `DOCLING_SERVE_ALLOWED_PRIVATE_IPS` | `null` | IP addresses and CIDR ranges that HTTP sources may be fetched from although they are not public, e.g. `172.28.0.0/16` for a dedicated Docker network holding MinIO, or `10.0.0.5` for a single host. Accepts a JSON array or comma-separated string. Entries are stored in CIDR form (`10.0.0.5` becomes `10.0.0.5/32`); an entry that is not an IP or CIDR, such as a hostname, or a range with host bits set, such as `172.28.5.0/16`, stops the server at startup. Added to Docling's `DOCLINGCORE_ALLOWED_PRIVATE_IPS`. See [HTTP sources on private networks](#http-sources-on-private-networks). |
|  | `DOCLING_SERVE_DEFAULT_PIPELINE` | `standard` | Pipeline used for PDF and image inputs when a request does not set `pipeline`. `DOCLING_SERVE_LOAD_MODELS_AT_BOOT` warms up this pipeline. Must be one of `DOCLING_SERVE_ALLOWED_PIPELINES`, otherwise the server does not start. |
|  | `DOCLING_SERVE_ALLOWED_PIPELINES` | `null` (all supported pipelines) | List of pipelines a request may select with `pipeline`. Accepts a JSON array or comma-separated string of the supported pipelines, `standard` and `vlm`. Other values are rejected with a 422. Only PDF and image inputs are affected; office and HTML formats always use the simple pipeline. For example, allow only the VLM pipeline with `DOCLING_SERVE_ALLOWED_PIPELINES=vlm` and `DOCLING_SERVE_DEFAULT_PIPELINE=vlm`. |
|  | `DOCLING_SERVE_SYNC_POLL_INTERVAL` | `2` | Number of seconds to sleep between polling the task status in the sync endpoints. |
|  | `DOCLING_SERVE_MAX_SYNC_WAIT` | `120` | Max number of seconds a synchronous endpoint is waiting for the task completion. |
|  | `DOCLING_SERVE_LOAD_MODELS_AT_BOOT` | `True` | If enabled, the models for the default options will be loaded at boot. |
|  | `DOCLING_SERVE_IDLE_UNLOAD_SECONDS` | `0` | Seconds without unfinished local jobs before releasing converter and allocator caches. `0` disables cleanup; positive values require the local engine. |
|  | `DOCLING_SERVE_OPTIONS_CACHE_SIZE` | `2` | How many DocumentConveter objects (including their loaded models) to keep in the cache. |
|  | `DOCLING_SERVE_QUEUE_MAX_SIZE` | | Size of the pages queue. Potentially so many pages opened at the same time. |
|  | `DOCLING_SERVE_OCR_BATCH_SIZE` | | Batch size for the OCR stage. |
|  | `DOCLING_SERVE_LAYOUT_BATCH_SIZE` | | Batch size for the layout detection stage. |
|  | `DOCLING_SERVE_TABLE_BATCH_SIZE` | | Batch size for the table structure stage. |
|  | `DOCLING_SERVE_BATCH_POLLING_INTERVAL_SECONDS` | | Wait time for gathering pages before starting a stage processing. |
|  | `DOCLING_SERVE_CORS_ORIGINS` | `["*"]` | A list of origins that should be permitted to make cross-origin requests. |
|  | `DOCLING_SERVE_CORS_METHODS` | `["*"]` | A list of HTTP methods that should be allowed for cross-origin requests. |
|  | `DOCLING_SERVE_CORS_HEADERS` | `["*"]` | A list of HTTP request headers that should be supported for cross-origin requests. |
|  | `DOCLING_SERVE_API_KEY` | | If specified, all the API requests must contain the header `X-Api-Key` with this value. |
|  | `DOCLING_SERVE_ENG_KIND` | `local` | The compute engine to use for the async tasks. Possible values are `local`, `rq` and `ray`. See below for more configurations of the engines. |

### Server identity

Request coordinates and the server configuration are separate. The credentials and
the identity of the server, for example for managed artifact storage
(`DOCLING_SERVE_ARTIFACT_STORAGE_*`), are for the server only. A source or target in
a request must contain its own credentials. This table shows the requests that are
rejected with a 422 by default, because the connector would use the server identity:

| Connector | Rejected when |
| ----------|-------------- |
| `s3` | `access_key` and `secret_key` are not set. |
| `google_cloud_storage` | `service_account_key` is not set. |
| `google_drive` | `credentials_path` or `token_path` is set. They are file paths on the server. Use `credentials` and `refresh_token`. |
| `azure_blob` | `connection_string` is not set. |
| `opensearch_doc`, `opensearch_chunks` | `auth.kind` is `aws_iam` without static keys. |

Set `DOCLING_SERVE_ALLOW_SERVER_IDENTITY_FOR_TASKS=true` in the API and in all workers to
accept these requests.

> **Security risk.** With this setting, every client that can call the API acts with
> the identity of the server:
>
> - A client can read and write all storage that the identity can reach. If the same
>   identity is used for managed artifact storage, this includes the results of other
>   users and tenants.
> - The client selects the endpoint. Temporary session tokens can go to a host that
>   the client controls.
> - On a cloud host without a configured identity, the SDK can use the identity of the
>   node.
>
> Enable it only if you trust all clients with this access. Set
> `DOCLING_SERVE_API_KEY`, use an identity that can reach only the necessary buckets,
> and do not use that identity for managed artifact storage.

### S3 URL lifetime with temporary credentials

An S3 presigned URL stops when its own lifetime ends or when the credentials that
signed it expire, whichever is first. This applies when the server signs the URLs of
the managed artifact storage with temporary credentials, for example from an IAM role.
The `url_expires_at` value in the response does not include this limit. Thus a URL can
stop before that time.

AWS sets the lifetime of the credentials:

| Identity | Usual credential lifetime |
| ---------|-------------------------- |
| EKS with IAM roles for service accounts (IRSA) | 1 hour. A higher maximum session duration on the role does not change this. |
| EKS Pod Identity | Approximately 6 hours, or 1 hour with a target role. |
| EC2 instance role | Approximately 6 hours. |
| ECS task role | 1 to 6 hours. |
| Static access keys of an IAM user | No expiry. |

The server uses the same credentials again until they are near their expiry. It starts
to refresh them when less than 15 minutes remain. Thus a new URL can have a remaining
lifetime of only approximately 15 minutes, or less if the refresh is late.

- With temporary credentials, set `DOCLING_SERVE_ARTIFACT_STORAGE_PRESIGN_TTL_SECONDS`
  to `900` or less, and download the artifacts immediately.
- If clients need URLs with a longer lifetime, use static access keys.

### HTTP sources on private networks

To protect against server-side request forgery, Docling refuses to fetch an
`http` source whose host resolves to an address that is not public: private
(`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), loopback, link-local and
similar ranges. The request then fails with `URL is not allowed`.

When documents live on your own network, for example presigned URLs from a
MinIO container in the same Docker Compose stack, list the addresses the server
may fetch from in `DOCLING_SERVE_ALLOWED_PRIVATE_IPS`:

```yaml
services:
  docling-serve:
    image: quay.io/docling-project/docling-serve
    environment:
      # The subnet of the network below, so MinIO is reachable whatever IP it gets.
      DOCLING_SERVE_ALLOWED_PRIVATE_IPS: "172.28.0.0/16"
    networks: [docs]
  minio:
    image: quay.io/minio/minio
    command: server /data
    networks: [docs]

networks:
  docs:
    ipam:
      config:
        - subnet: 172.28.0.0/16
```

Entries are IP addresses or CIDR ranges, not hostnames: the check applies to
the address a hostname resolves to, so pin the network's subnet as above, or
give MinIO a fixed address (`ipv4_address`) and list it alone, e.g.
`172.28.0.10/32`.

Keep the list as narrow as you can. An allowlisted range exposes every service
in it, on every port, to any client that can submit an `http` source, and the
converted content is returned to that client. A dedicated network that holds
only MinIO and docling-serve, or a fixed MinIO address with a `/32`, keeps this
tight. Avoid broad ranges such as `172.16.0.0/12`, which covers every Docker
bridge network on the host and the host gateway (`172.17.0.1`).

At startup the server logs the resulting allowlist, and warns when an entry
includes loopback, `0.0.0.0` or `::` (which reach the local host), link-local
addresses, or cloud metadata services (`169.254.169.254`, `fd00:ec2::254`,
`100.100.100.200`, `192.0.0.192`). `0.0.0.0/0` and `::/0` turn the
private-address check off entirely.

Every address a hostname resolves to must be allowed, or the fetch is refused.
If the name also resolves to an IPv6 address (dual-stack), list that range too.

On Kubernetes, list the ClusterIP of the storage Service as a `/32`
(`kubectl get service minio -o jsonpath='{.spec.clusterIP}'`) rather than the
pod CIDR, which would expose every pod in the cluster.

The setting applies to the API server and the RQ workers. With the Ray engine,
also pass `DOCLINGCORE_ALLOWED_PRIVATE_IPS` (a JSON array) to the Ray workers
through `DOCLING_SERVE_ENG_RAY_RUNTIME_ENV`, for example
`{"env_vars": {"DOCLINGCORE_ALLOWED_PRIVATE_IPS": "[\"172.28.0.0/16\"]"}}`.

### Configuration File Support

Docling Serve supports loading configuration from YAML or JSON files. This is useful for complex configurations with nested structures.

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_SERVE_CONFIG_FILE` | | Path to a YAML or JSON configuration file. Environment variables take precedence over config file values. See [examples/config.yaml](../examples/config.yaml) and [examples/config.json](../examples/config.json) for examples. |

**Priority Order:** Environment variables > Config file > Defaults

### Logging Configuration

Docling Serve supports both traditional text-based logging and structured JSON logging. JSON logging is particularly useful for production deployments, log aggregation systems, and observability platforms.

#### JSON Logging

Enable JSON logging by setting:

```bash
export DOCLING_SERVE_LOG_FORMAT=json
```

Or in a YAML config file:

```yaml
log_format: json
```

**JSON Log Format Example:**

```json
{
  "timestamp": "2026-05-27T13:11:27.767Z",
  "level": "INFO",
  "logger": "docling_serve.app",
  "message": "Processing document",
  "RequestID": "req-123",
  "UserID": "user-456"
}
```

#### Request Header Propagation

HTTP request headers can be automatically propagated to all logs during a request's lifecycle. This is useful for tracking requests across distributed systems, correlating logs, and debugging.

**Configuration:**

```bash
# Set the header prefix (default: X-Docling-Log-)
export DOCLING_SERVE_LOG_HEADER_PREFIX="X-Docling-Log-"
```

**Usage Example:**

When making a request with custom headers:

```bash
curl -H "X-Docling-Log-RequestID: req-abc-123" \
     -H "X-Docling-Log-UserID: user-xyz-456" \
     -H "X-Docling-Log-TraceID: trace-789" \
     http://localhost:5001/v1/convert
```

All logs generated during this request will include:

```json
{
  "timestamp": "2026-05-27T13:11:27.767Z",
  "level": "INFO",
  "logger": "docling_serve.app",
  "message": "Starting document conversion",
  "RequestID": "req-abc-123",
  "UserID": "user-xyz-456",
  "TraceID": "trace-789"
}
```

**Key Features:**

- Headers are matched case-insensitively
- The prefix is stripped from the header name in logs (e.g., `X-Docling-Log-RequestID` → `RequestID`)
- Works with both JSON and text log formats (though structured fields are only visible in JSON)
- Thread-safe and works correctly with async operations
- Context is automatically cleared after each request

**Common Use Cases:**

- **Request Tracking:** Add `X-Docling-Log-RequestID` to track requests across services
- **User Context:** Add `X-Docling-Log-UserID` to associate logs with specific users
- **Distributed Tracing:** Add `X-Docling-Log-TraceID` for correlation with tracing systems
- **Session Tracking:** Add `X-Docling-Log-SessionID` to group related requests

### DoclingConverterManager Configuration

The following options control the behavior of the Docling converter, including preset management and engine restrictions.

#### VLM Pipeline Control

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_VLM_PRESET` | `granite_docling_v2_500m` | Default VLM preset to use when user specifies "default". |
| `DOCLING_SERVE_ALLOWED_VLM_PRESETS` | `null` (all allowed) | List of allowed VLM preset IDs. Accepts JSON array (`'["preset1", "preset2"]'`) or comma-separated string (`preset1,preset2`). When set, only these presets can be used. |
| `DOCLING_SERVE_CUSTOM_VLM_PRESETS` | `{}` | Custom VLM presets defined by admin. Must be a JSON object mapping preset IDs to VlmConvertOptions. Example: `'{"my_preset": {"engine": "openai", "model": "gpt-4-vision"}}'` |
| `DOCLING_SERVE_ALLOWED_VLM_ENGINES` | `null` (all allowed) | List of allowed VLM engine types. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_ALLOW_CUSTOM_VLM_CONFIG` | `false` | Whether users can specify fully custom VLM engine configurations. |

#### Extraction Control

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_EXTRACTION_PRESET` | `nuextract_2b` | Extraction preset used when a request does not select one. |
| `DOCLING_SERVE_ALLOWED_EXTRACTION_PRESETS` | `null` (all allowed) | Allow-list of built-in and operator-defined extraction preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_EXTRACTION_PRESETS` | `{}` | JSON object mapping operator-defined preset IDs to complete `ExtractionVlmOptions`. Operator presets override built-ins with the same ID. |
| `DOCLING_SERVE_ALLOWED_EXTRACTION_ENGINES` | `null` (all allowed) | Allow-list of extraction engine types. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_ALLOWED_EXTRACTION_FORMATS` | `null` (Docling defaults) | Input formats enabled for extraction, for example `pdf,image`. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_ALLOW_CUSTOM_EXTRACTION_CONFIG` | `false` | Whether clients may submit raw extraction configurations. This does not control operator-defined presets. |
| `DOCLING_SERVE_ALLOW_EXTRACTION_NATIVE_TEMPLATE` | `false` | Whether requests may send `extraction_spec.native_template`. The template goes to the model as is, so it is free caller text in the prompt. When `false`, a request with it gets 422. |
| `DOCLING_SERVE_ALLOW_EXTRACTION_INSTRUCTIONS` | `true` | Whether requests may send `extraction_spec.instructions` (free text added to the prompt). When `false`, a request with it gets 422. |
| `DOCLING_SERVE_MAX_EXTRACTION_INSTRUCTIONS_LENGTH` | `2000` | Maximum number of characters in `extraction_spec.instructions`. Longer instructions get 422. |
| `DOCLING_SERVE_MAX_EXTRACTION_SCHEMA_SIZE` | `65536` | Maximum size in bytes of `extraction_spec.json_schema` and of `extraction_spec.native_template`, each as compact JSON. Larger values get 422. |
| `DOCLING_SERVE_MAX_EXTRACTION_SCHEMA_KEYS` | `500` | Maximum number of object keys (property names and keywords) in `json_schema` and in `native_template`, each. More keys get 422. |
| `DOCLING_SERVE_MAX_EXTRACTION_SCHEMA_DEPTH` | `32` | Maximum nesting depth of objects and arrays in `json_schema` and in `native_template`, each. Deeper values get 422. |
| `DOCLING_SERVE_STRIP_EXTRACTION_SCHEMA_ANNOTATIONS` | `false` | When `true`, generic chat presets get the `json_schema` text without `title`, `description`, `examples`, `default` and `$comment`. The validation still uses the full schema. NuExtract presets never get these annotations. |

All extraction input checks run at admission, before the task is queued. The strictest configuration is `ALLOW_EXTRACTION_NATIVE_TEMPLATE=false`, `ALLOW_EXTRACTION_INSTRUCTIONS=false` and `STRIP_EXTRACTION_SCHEMA_ANNOTATIONS=true`: then only field names and types reach the model. These settings do not cover the text of the documents.

`/v1/capabilities` reports these limits in `extraction.input`, together with the accepted input formats, so clients can check a request before they send it. `STRIP_EXTRACTION_SCHEMA_ANNOTATIONS` is not reported: it changes only what the model gets.

#### Picture Description Control

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_PICTURE_DESCRIPTION_PRESET` | `smolvlm` | Default picture description preset. |
| `DOCLING_SERVE_ALLOWED_PICTURE_DESCRIPTION_PRESETS` | `null` (all allowed) | List of allowed picture description preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_PICTURE_DESCRIPTION_PRESETS` | `{}` | Custom picture description presets. Must be a JSON object. |
| `DOCLING_SERVE_ALLOWED_PICTURE_DESCRIPTION_ENGINES` | `null` (all allowed) | List of allowed picture description engine types. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_ALLOW_CUSTOM_PICTURE_DESCRIPTION_CONFIG` | `false` | Whether users can specify custom picture description configurations. |

#### Code/Formula Control

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_CODE_FORMULA_PRESET` | `granite_docling` | Default code/formula preset. |
| `DOCLING_SERVE_ALLOWED_CODE_FORMULA_PRESETS` | `null` (all allowed) | List of allowed code/formula preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_CODE_FORMULA_PRESETS` | `{}` | Custom code/formula presets. Must be a JSON object. |
| `DOCLING_SERVE_ALLOWED_CODE_FORMULA_ENGINES` | `null` (all allowed) | List of allowed code/formula engine types. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_ALLOW_CUSTOM_CODE_FORMULA_CONFIG` | `false` | Whether users can specify custom code/formula configurations. |

#### Table Structure Control

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_TABLE_STRUCTURE_KIND` | `docling_tableformer` | Default table structure kind used when user doesn't provide custom config. |
| `DOCLING_SERVE_ALLOWED_TABLE_STRUCTURE_KINDS` | `null` (all allowed) | List of allowed table structure kinds. The default kind is always implicitly allowed. Accepts JSON array or comma-separated string. Use this to block specific plugin kinds for security or policy reasons. |
| `DOCLING_SERVE_DEFAULT_TABLE_STRUCTURE_PRESET` | `tableformer_v1_accurate` | Default table structure preset to use when user specifies "default". |
| `DOCLING_SERVE_ALLOWED_TABLE_STRUCTURE_PRESETS` | `null` (all allowed) | List of allowed table structure preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_TABLE_STRUCTURE_PRESETS` | `{}` | Custom table structure presets. Must be a JSON object mapping preset IDs to table structure options with 'kind' field. |

#### Layout Control

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_LAYOUT_KIND` | `docling_layout_default` | Default layout kind used when user doesn't provide custom config. |
| `DOCLING_SERVE_ALLOWED_LAYOUT_KINDS` | `null` (all allowed) | List of allowed layout kinds. The default kind is always implicitly allowed. Accepts JSON array or comma-separated string. Use this to block specific plugin kinds for security or policy reasons. |
| `DOCLING_SERVE_DEFAULT_LAYOUT_PRESET` | `docling_layout_default` | Default layout preset to use when user specifies "default". |
| `DOCLING_SERVE_ALLOWED_LAYOUT_PRESETS` | `null` (all allowed) | List of allowed layout preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_LAYOUT_PRESETS` | `{}` | Custom layout presets. Must be a JSON object mapping preset IDs to layout options with 'kind' field. |

#### OCR Control

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_OCR_PRESET` | `auto` | Default OCR preset to use when user specifies "default". |
| `DOCLING_SERVE_ALLOWED_OCR_PRESETS` | `null` (all allowed) | List of allowed OCR preset IDs (`ocr_preset`). Each registered OCR kind is available as a preset of the same name. The `default` preset and the custom presets are always allowed; requests with another preset are rejected with 422. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_OCR_PRESETS` | `{}` | Custom OCR presets. Must be a JSON object mapping preset IDs to OCR options with 'kind' field. |
| `DOCLING_SERVE_DEFAULT_OCR_KIND` | `auto` | Default OCR kind used when user doesn't provide custom config. |
| `DOCLING_SERVE_ALLOWED_OCR_KINDS` | `null` (all allowed) | List of allowed OCR kinds. The default kind is always implicitly allowed. Accepts JSON array or comma-separated string. Use this to block specific plugin kinds for security or policy reasons. |

#### Chart Extraction Control

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_CHART_EXTRACTION_PRESET` | `granite_vision_v4` | Default chart extraction preset to use when user specifies "default". |
| `DOCLING_SERVE_ALLOWED_CHART_EXTRACTION_PRESETS` | `null` (all allowed) | List of allowed chart extraction preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_CHART_EXTRACTION_PRESETS` | `{}` | Custom chart extraction presets. Must be a JSON object mapping preset IDs to ChartExtractionVlmEngineOptions. |
| `DOCLING_SERVE_ALLOWED_CHART_EXTRACTION_ENGINES` | `null` (all allowed) | List of allowed chart extraction engine types. Accepts JSON array or comma-separated string. |

#### Picture Classification Control

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_PICTURE_CLASSIFICATION_PRESET` | `document_figure_classifier_v2` | Default picture classification preset to use when user specifies "default". |
| `DOCLING_SERVE_ALLOWED_PICTURE_CLASSIFICATION_PRESETS` | `null` (all allowed) | List of allowed picture classification preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_PICTURE_CLASSIFICATION_PRESETS` | `{}` | Custom picture classification presets. Must be a JSON object mapping preset IDs to picture classification options. |

#### Chunking Control

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_CHUNKING_PRESET` | `granite_embedding_278m` | Default chunking preset (`chunking_preset`) to use when user specifies "default". |
| `DOCLING_SERVE_ALLOWED_CHUNKING_PRESETS` | `null` (all allowed) | List of allowed chunking preset IDs. Accepts JSON array or comma-separated string. |
| `DOCLING_SERVE_CUSTOM_CHUNKING_PRESETS` | `{}` | Custom chunking presets. Must be a JSON object mapping preset IDs to chunking options. |

#### ASR Control (audio and video inputs)

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_DEFAULT_ASR_PRESET` | `default` | Default ASR preset (`asr_preset`) to use when user specifies "default". `default` is Docling's default ASR model; another value names a Docling ASR preset such as `whisper_turbo`. A wrong value stops the server at startup. |
| `DOCLING_SERVE_ALLOWED_ASR_PRESETS` | `null` (all allowed) | List of allowed ASR preset IDs. Accepts JSON array or comma-separated string. |

**Configuration Examples:**

Using JSON arrays in environment variables:
```bash
export DOCLING_SERVE_ALLOWED_VLM_PRESETS='["granite_docling", "custom_preset"]'
export DOCLING_SERVE_CUSTOM_VLM_PRESETS='{"my_preset": {"engine": "openai"}}'
```

Using comma-separated strings (for lists only):
```bash
export DOCLING_SERVE_ALLOWED_VLM_PRESETS="granite_docling,custom_preset"
export DOCLING_SERVE_ALLOWED_LAYOUT_KINDS="docling_layout_default,layout_object_detection"
```

Using a configuration file (recommended for complex setups):
```bash
export DOCLING_SERVE_CONFIG_FILE=config.yaml
```

See [examples/config.yaml](../examples/config.yaml) for a complete configuration file example.

### Docling configuration

Some Docling settings, mostly about performance, are exposed as environment variable which can be used also when running Docling Serve.

| ENV | Default | Description |
| ----|---------|-------------|
| `DOCLING_NUM_THREADS` | `4` | Number of concurrent threads used for the `torch` CPU execution. |
| `DOCLING_DEVICE` | | Device used for the model execution. Valid values are `cpu`, `cuda`, `mps`. When unset, the best device is chosen. For CUDA-enabled environments, you can choose which GPU using the syntax `cuda:0`, `cuda:1`, ... |
| `DOCLING_PERF_PAGE_BATCH_SIZE` | `4` | Number of pages processed in the same batch. |
| `DOCLING_PERF_ELEMENTS_BATCH_SIZE` | `8` | Number of document items/elements processed in the same batch during enrichment. |
| `DOCLING_DEBUG_PROFILE_PIPELINE_TIMINGS` | `false` | When enabled, Docling will provide detailed timings information. |


### Compute engine

Docling Serve can be deployed with several possible of compute engine.
The selected compute engine will be running all the async jobs.

#### Local engine

The following table describes the options to configure the Docling Serve local engine.

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_LOC_NUM_WORKERS` | 2 | Number of workers/threads processing the incoming tasks. |
| `DOCLING_SERVE_ENG_LOC_SHARE_MODELS` | False | If true, each process will share the same models among all thread workers. Otherwise, one instance of the models is allocated for each worker thread. |

#### RQ engine

The following table describes the options to configure the Docling Serve RQ engine.

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_RQ_REDIS_URL` | (required) | The connection Redis url, e.g. `redis://localhost:6373/` |
| `DOCLING_SERVE_ENG_RQ_QUEUE_NAME` | `convert` | The RQ queue name used by API instances and workers. Set this to route jobs to a non-default queue. Accepts a comma-separated list (e.g. `convert-interactive,convert-background`): API instances enqueue to the first name, while `rq-worker` processes drain the queues in the listed order, so every dequeue prefers the first non-empty queue. |
| `DOCLING_SERVE_ENG_RQ_RESULTS_PREFIX` | `docling:results` | The prefix used for storing the results in Redis. |
| `DOCLING_SERVE_ENG_RQ_SUB_CHANNEL` | `docling:updates` | The channel key name used for storing communicating updates between the workers and the orchestrator. |
| `DOCLING_SERVE_ENG_RQ_RESULTS_TTL` | `14400` (4 hours) | Time To Live (in seconds) for RQ job results in Redis. This controls how long job results are kept before being automatically deleted. |
| `DOCLING_SERVE_ENG_RQ_FAILURE_TTL` | `14400` (4 hours) | Time To Live (in seconds) for failed RQ jobs in Redis, the counterpart of `DOCLING_SERVE_ENG_RQ_RESULTS_TTL` for jobs that end with an error. |
| `DOCLING_SERVE_ENG_RQ_JOB_TIMEOUT` | `14400` (4 hours) | Maximum runtime (in seconds) of a single RQ job before the worker aborts it with a `JobTimeoutException`. Raise it for long conversions (large documents, CPU-only inference, enrichments), or set `-1` to disable the limit and rely on `DOCLING_SERVE_MAX_DOCUMENT_TIMEOUT` / the request's `document_timeout` instead. The value is baked into each job when it is enqueued, so it must be set on the instances serving the API, not on the RQ workers, and jobs already in the queue keep the value they were enqueued with. Do not set `0` — RQ treats it as unset and falls back to its own 180 s default. |
| `DOCLING_SERVE_ENG_RQ_REDIS_MAX_CONNECTIONS` | `50` | Maximum number of connections in the Redis connection pool. Increase this value when scaling to many RQ workers (e.g., 100 for 10+ workers). |
| `DOCLING_SERVE_ENG_RQ_REDIS_SOCKET_TIMEOUT` | `None` | Socket timeout in seconds for Redis operations. If not set, uses Redis client default. Set to a value (e.g., 5.0) if you experience timeout issues. |
| `DOCLING_SERVE_ENG_RQ_REDIS_SOCKET_CONNECT_TIMEOUT` | `None` | Socket connect timeout in seconds for establishing Redis connections. If not set, uses Redis client default. Set to a value (e.g., 5.0) for slow networks. |
| `DOCLING_SERVE_ENG_RQ_REDIS_HEALTH_CHECK_INTERVAL` | `30.0` | Seconds a pooled Redis connection may stay idle before it is checked with a `PING` on reuse. Stale connections (e.g. dropped by a load balancer or after a Redis failover) are then reconnected instead of failing the request. Set to `0` to disable. |
| `DOCLING_SERVE_ENG_RQ_REDIS_GATE_CONCURRENCY` | `None` (max connections minus reserved connections, at least 1) | Maximum number of Redis operations on behalf of API requests (e.g. enqueueing a task or reading its status) a docling-serve process runs at the same time. Requests that cannot get a slot in time are answered with `503` and `Retry-After: 1`. |
| `DOCLING_SERVE_ENG_RQ_REDIS_GATE_RESERVED_CONNECTIONS` | `10` | Connections of the Redis pool kept free for background and internal work when `DOCLING_SERVE_ENG_RQ_REDIS_GATE_CONCURRENCY` is not set. |
| `DOCLING_SERVE_ENG_RQ_REDIS_GATE_WAIT_TIMEOUT` | `0.25` | Seconds a request waits for a slot of the Redis gate before it is answered with `503`. With `0` a request does not wait when all slots are taken. |
| `DOCLING_SERVE_ENG_RQ_REDIS_GATE_STATUS_POLL_WAIT_TIMEOUT` | `5.0` | Same as `DOCLING_SERVE_ENG_RQ_REDIS_GATE_WAIT_TIMEOUT`, for the status polling requests. |
| `DOCLING_SERVE_ENG_RQ_ZOMBIE_REAPER_INTERVAL` | `300.0` | Seconds between two runs of the cleanup that drops finished tasks from the in-memory task tracking of a docling-serve process. |
| `DOCLING_SERVE_ENG_RQ_ZOMBIE_REAPER_MAX_AGE` | `3600.0` | Seconds after which a finished task is dropped from the in-memory task tracking by that cleanup. |

**Scaling Recommendations for RQ Engine:**

- **Small deployments (1-4 workers):** Default settings (50 connections) are sufficient
- **Medium deployments (5-10 workers):** Set `DOCLING_SERVE_ENG_RQ_REDIS_MAX_CONNECTIONS=100`
- **Large deployments (10+ workers):** Set `DOCLING_SERVE_ENG_RQ_REDIS_MAX_CONNECTIONS=150-200`
- **Timeout settings:** Only set if experiencing connection issues. Start with 5.0 seconds for both timeouts.
- Ensure your Redis server's `maxclients` setting can accommodate all connections from all docling-serve instances and RQ workers

#### Ray engine

The following table describes the options to connect the Docling Serve Ray engine to Ray and Redis.

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_RAY_ADDRESS` | (required) | The address of the Ray cluster, e.g. `ray://ray-head:10001`. Use `auto` or `local` to let Ray detect a running cluster or start a local one. |
| `DOCLING_SERVE_ENG_RAY_NAMESPACE` | `docling` | The Ray namespace used for the engine. |
| `DOCLING_SERVE_ENG_RAY_RUNTIME_ENV` | `None` | Optional Ray runtime environment, as a JSON object. |
| `DOCLING_SERVE_ENG_RAY_ENABLE_MTLS` | `false` | Enable mTLS for the connection to the Ray cluster. Requires `DOCLING_SERVE_ENG_RAY_CLUSTER_NAME`. |
| `DOCLING_SERVE_ENG_RAY_CLUSTER_NAME` | `None` | Name of the Ray cluster, used to generate the mTLS certificates. |
| `DOCLING_SERVE_ENG_RAY_REDIS_URL` | (required) | The connection Redis url, e.g. `redis://localhost:6373/`. Redis Sentinel (`redis+sentinel://...`) and Redis Cluster (`redis://...?cluster=true`) urls are supported. |
| `DOCLING_SERVE_ENG_RAY_REDIS_MAX_CONNECTIONS` | `50` | Maximum number of connections in the Redis connection pool. |
| `DOCLING_SERVE_ENG_RAY_REDIS_SOCKET_TIMEOUT` | `None` | Socket timeout in seconds for Redis operations. If not set, uses Redis client default. |
| `DOCLING_SERVE_ENG_RAY_REDIS_SOCKET_CONNECT_TIMEOUT` | `None` | Socket connect timeout in seconds for establishing Redis connections. If not set, uses Redis client default. |
| `DOCLING_SERVE_ENG_RAY_REDIS_GATE_CONCURRENCY` | `None` (max connections minus reserved connections, at least 1) | Maximum number of Redis operations on behalf of API requests (e.g. enqueueing a task or reading its status) a docling-serve process runs at the same time. Requests that cannot get a slot in time are answered with `503` and `Retry-After: 1`. |
| `DOCLING_SERVE_ENG_RAY_REDIS_GATE_RESERVED_CONNECTIONS` | `10` | Connections of the Redis pool kept free for background and internal work when `DOCLING_SERVE_ENG_RAY_REDIS_GATE_CONCURRENCY` is not set. |
| `DOCLING_SERVE_ENG_RAY_REDIS_GATE_WAIT_TIMEOUT` | `0.25` | Seconds a request waits for a slot of the Redis gate before it is answered with `503`. With `0` a request does not wait when all slots are taken. |
| `DOCLING_SERVE_ENG_RAY_REDIS_GATE_STATUS_POLL_WAIT_TIMEOUT` | `5.0` | Currently not used by the engine. |
| `DOCLING_SERVE_ENG_RAY_RESULTS_PREFIX` | `docling:ray:results` | The prefix used for storing the results in Redis. |
| `DOCLING_SERVE_ENG_RAY_SUB_CHANNEL` | `docling:ray:updates` | The Redis pub/sub channel used for the task updates. |
| `DOCLING_SERVE_ENG_RAY_SCRATCH_DIR` | `None` (the Docling Serve scratch directory) | Directory for the temporary files written during processing. |
| `DOCLING_SERVE_ENG_RAY_LOG_LEVEL` | `INFO` | Log level of the Ray engine components. Possible values are `DEBUG`, `INFO`, `WARNING` and `ERROR`. |
| `DOCLING_SERVE_ENG_RAY_TENANT_ID_HEADER` | `X-Tenant-Id` | Name of the request header which carries the tenant of a request. The Ray engine schedules tasks fairly between tenants and applies its limits per tenant. Requests without the header belong to the tenant `default`. |

#### Ray engine scheduling and tenant limits

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_RAY_MAX_CONCURRENT_TASKS` | `5` | Maximum work a tenant has in progress at the same time: its running tasks and, when a task is split into slices, its in-flight converter calls. |
| `DOCLING_SERVE_ENG_RAY_MAX_QUEUED_TASKS` | `None` (unlimited) | Maximum number of tasks a tenant can have in the queue. |
| `DOCLING_SERVE_ENG_RAY_ENABLE_QUEUE_LIMIT_REJECTION` | `false` | Reject a new task of a tenant which is over its limits. When `false`, the task is enqueued anyway and a warning is logged. |
| `DOCLING_SERVE_ENG_RAY_MAX_DOCUMENTS` | `None` (unlimited) | Maximum number of documents a tenant has in processing at the same time. |
| `DOCLING_SERVE_ENG_RAY_ENABLE_DOCUMENT_LIMITS` | `false` | Currently not used by the engine: the document limit applies whenever `DOCLING_SERVE_ENG_RAY_MAX_DOCUMENTS` is set. |
| `DOCLING_SERVE_ENG_RAY_DISPATCHER_INTERVAL` | `30.0` | Seconds between two periodic resyncs of the dispatcher. The dispatcher wakes up immediately on new work; this is the fallback for reconciliation and missed wakeups. |
| `DOCLING_SERVE_ENG_RAY_SUPERVISOR_POLL_INTERVAL` | `5.0` | Seconds between two health checks of the dispatcher. |
| `DOCLING_SERVE_ENG_RAY_ENABLE_HEARTBEAT` | `true` | Let the dispatcher record a heartbeat in Redis. |
| `DOCLING_SERVE_ENG_RAY_ENABLE_PDF_PAGE_SLICE_FANOUT` | `false` | Split large PDF documents into page slices which are converted in parallel by several converter replicas. |
| `DOCLING_SERVE_ENG_RAY_MAX_PAGE_SLICE_SIZE` | `32` | Maximum number of pages in a slice when the page slice fan-out is enabled. |
| `DOCLING_SERVE_ENG_RAY_MAX_PAGE_SLICE_PARALLELISM` | `None` | Deprecated and ignored. The fan-out concurrency is governed by `DOCLING_SERVE_ENG_RAY_MAX_CONCURRENT_TASKS`. |

#### Ray engine autoscaling and resources

The Ray engine runs two Ray Serve deployments, the converters and the coordinators, and one dispatcher actor.

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_RAY_MIN_ACTORS` | `1` | Minimum number of converter replicas. |
| `DOCLING_SERVE_ENG_RAY_MAX_ACTORS` | `10` | Maximum number of converter replicas. |
| `DOCLING_SERVE_ENG_RAY_TARGET_REQUESTS_PER_REPLICA` | `1.0` | Number of concurrent requests per converter replica the autoscaler aims for. |
| `DOCLING_SERVE_ENG_RAY_MAX_ONGOING_REQUESTS_PER_REPLICA` | `None` (the target requests per replica) | Hard cap on the in-flight requests of a converter replica. Must not be lower than `DOCLING_SERVE_ENG_RAY_TARGET_REQUESTS_PER_REPLICA`. |
| `DOCLING_SERVE_ENG_RAY_CONVERTER_MAX_REPLICAS_PER_NODE` | `None` (no cap) | Hard cap on the converter replicas per Ray node. |
| `DOCLING_SERVE_ENG_RAY_CONVERTER_ACTOR_NUM_CPUS` | `1.0` | Ray CPU request of a converter replica. Replaces the deprecated `DOCLING_SERVE_ENG_RAY_NUM_CPUS_PER_ACTOR`. |
| `DOCLING_SERVE_ENG_RAY_CONVERTER_ACTOR_MEMORY_REQUEST` | `None` | Ray memory request of a converter replica. Accepts a size such as `8Gi` or `512MB`. Replaces the deprecated `DOCLING_SERVE_ENG_RAY_MEMORY_LIMIT_PER_ACTOR`. |
| `DOCLING_SERVE_ENG_RAY_UPSCALE_DELAY_S` | `30.0` | Seconds the autoscaler waits before adding replicas. |
| `DOCLING_SERVE_ENG_RAY_DOWNSCALE_DELAY_S` | `600.0` | Seconds the autoscaler waits before removing replicas. |
| `DOCLING_SERVE_ENG_RAY_COORDINATOR_MIN_ACTORS` | `None` (`DOCLING_SERVE_ENG_RAY_MIN_ACTORS`) | Minimum number of coordinator replicas. |
| `DOCLING_SERVE_ENG_RAY_COORDINATOR_MAX_ACTORS` | `None` (`DOCLING_SERVE_ENG_RAY_MAX_ACTORS`) | Maximum number of coordinator replicas. |
| `DOCLING_SERVE_ENG_RAY_COORDINATOR_TARGET_REQUESTS_PER_REPLICA` | `None` (the coordinator max ongoing requests, or the converter target when larger) | Number of concurrent requests per coordinator replica the autoscaler aims for. |
| `DOCLING_SERVE_ENG_RAY_COORDINATOR_MAX_ONGOING_REQUESTS_PER_REPLICA` | `8` | Hard cap on the in-flight requests of a coordinator replica. |
| `DOCLING_SERVE_ENG_RAY_COORDINATOR_MAX_REPLICAS_PER_NODE` | `None` (no cap) | Hard cap on the coordinator replicas per Ray node. With `1` the coordinators are spread one per node. |
| `DOCLING_SERVE_ENG_RAY_COORDINATOR_ACTOR_NUM_CPUS` | `0.25` | Ray CPU request of a coordinator replica. |
| `DOCLING_SERVE_ENG_RAY_COORDINATOR_ACTOR_MEMORY_REQUEST` | `None` (the converter memory request) | Ray memory request of a coordinator replica. Accepts a size such as `8Gi` or `512MB`. |
| `DOCLING_SERVE_ENG_RAY_DISPATCHER_NUM_CPUS` | `0.25` | Ray CPU request of the dispatcher actor. |
| `DOCLING_SERVE_ENG_RAY_DISPATCHER_MEMORY_REQUEST` | `None` | Ray memory request of the dispatcher actor. Accepts a size such as `8Gi` or `512MB`. |
| `DOCLING_SERVE_ENG_RAY_OBJECT_STORE_MEMORY` | `None` | Memory of the Ray object store. Accepts a size such as `8Gi` or `512MB`. |
| `DOCLING_SERVE_ENG_RAY_ENABLE_OOM_PROTECTION` | `true` | Let the converter replicas check their memory usage before a request. Needs `DOCLING_SERVE_ENG_RAY_CONVERTER_ACTOR_MEMORY_REQUEST`. |
| `DOCLING_SERVE_ENG_RAY_MEMORY_WARNING_THRESHOLD` | `0.9` | Fraction (0.0-1.0) of the converter memory request above which a converter replica logs a high memory usage warning. |

#### Ray engine retries and health

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_RAY_MAX_TASK_RETRIES` | `3` | Maximum number of retries of a failed conversion in a converter replica. |
| `DOCLING_SERVE_ENG_RAY_RETRY_DELAY` | `5.0` | Seconds to wait between two retries. |
| `DOCLING_SERVE_ENG_RAY_MAX_DOCUMENT_RETRIES` | `2` | Currently not used by the engine. |
| `DOCLING_SERVE_ENG_RAY_DISPATCHER_MAX_RESTARTS` | `-1` (unlimited) | Maximum number of times Ray restarts the dispatcher actor. |
| `DOCLING_SERVE_ENG_RAY_DISPATCHER_MAX_TASK_RETRIES` | `3` | Ray-level retries of the calls to the dispatcher actor. |
| `DOCLING_SERVE_ENG_RAY_DISPATCHER_RPC_TIMEOUT` | `5.0` | Timeout in seconds of a single health check call to the dispatcher actor. |
| `DOCLING_SERVE_ENG_RAY_LIVENESS_FAIL_AFTER` | `90.0` | Seconds the dispatcher must be continuously unhealthy before the liveness probe fails, so that Kubernetes restarts the pod. |
| `DOCLING_SERVE_ENG_RAY_REDIS_OPERATION_TIMEOUT` | `30.0` | Currently not used by the engine. |

#### Ray engine timeouts

The following table describes the timeout options of the Docling Serve Ray engine.

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_RAY_TASK_TIMEOUT` | `3600` | Maximum seconds per task. When it is exceeded, the task fails and is cancelled, including its in-flight converter calls. |
| `DOCLING_SERVE_ENG_RAY_DOCUMENT_TIMEOUT` | `300` | Per-document timeout the Ray orchestrator uses for its own checks, e.g. whether converter recycling is safe. It does not limit requests: the limit applied to a document is the request's `document_timeout`, or `DOCLING_SERVE_MAX_DOCUMENT_TIMEOUT` when the request does not set one. Keep the two equal. |
| `DOCLING_SERVE_ENG_RAY_GRACEFUL_SHUTDOWN_TIMEOUT_S` | `None` (Ray Serve default, 20 s) | Maximum seconds Ray Serve waits for a draining replica before force-killing it. |
| `DOCLING_SERVE_ENG_RAY_GRACEFUL_SHUTDOWN_WAIT_LOOP_S` | `None` (Ray Serve default) | Seconds between two checks whether a draining replica has finished its requests. |
| `DOCLING_SERVE_ENG_RAY_CONVERTER_REQUEST_TIMEOUT` | `None` (disabled) | Hard limit in seconds, per document, on a coordinator call to a converter replica, including the wait for a free replica. A backstop for conversions that run past the document timeout: set it well above that (e.g. 2x). A PDF slice that exceeds it is recorded as failed; any other task fails. |
| `DOCLING_SERVE_ENG_RAY_RECYCLE_CONVERTER_ON_ABANDONED_CONVERSION` | `true` | A cancelled converter call cannot stop its conversion thread. When enabled, a converter replica reports unhealthy while such a thread is still running more than `DOCLING_SERVE_ENG_RAY_ABANDONED_CONVERSION_GRACE_S` after the cancel, and Ray Serve replaces it. Only takes effect when `DOCLING_SERVE_ENG_RAY_GRACEFUL_SHUTDOWN_TIMEOUT_S` is at least `DOCLING_SERVE_ENG_RAY_DOCUMENT_TIMEOUT`, so the draining replica can finish the request it is serving. |
| `DOCLING_SERVE_ENG_RAY_ABANDONED_CONVERSION_GRACE_S` | `None` (document timeout + 60 s) | Seconds a conversion may keep running after its request was cancelled before the converter replica reports unhealthy. |

#### Ray engine state and metrics

| ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_ENG_RAY_RESULTS_TTL` | `14400` (4 hours) | Time To Live (in seconds) for the task results in Redis. |
| `DOCLING_SERVE_ENG_RAY_TASK_METADATA_TTL` | `604800` (7 days) | Seconds a finished task's metadata is kept in Redis. Never shorter than `DOCLING_SERVE_ENG_RAY_RESULTS_TTL`. `0` keeps finished tasks forever. |
| `DOCLING_SERVE_ENG_RAY_TENANT_METRICS_REFRESH_INTERVAL` | `30` | Seconds between two refreshes of the per-tenant Prometheus metrics (`ray_tenant_*`, `ray_total_*`). One docling-serve process at a time, chosen by a lock in Redis, reads them in the background and exports them; the other processes export only `ray_metrics_snapshot_leader` and the refresh failure counter. |
| `DOCLING_SERVE_ENG_RAY_GENERATE_METRICS` | `false` | Enable the Prometheus metrics of the converter replicas. |
| `DOCLING_SERVE_ENG_RAY_METRICS_PORT` | `8090` | Port on which Ray exports the metrics when `DOCLING_SERVE_ENG_RAY_GENERATE_METRICS` is enabled. |

### Web UI

With `DOCLING_SERVE_ENABLE_UI=true` the server hosts a small web app at `/ui` for trying conversions. It is a static bundle shipped inside the package and talks to the public API like any other client, with the same API key and policies.

- The options form is built from `/openapi.json` (deprecated options are hidden) and `/v1/capabilities`, so it only offers the presets, output formats, image export modes and targets the deployment allows. Without the capabilities endpoint, preset fields become free text; without the API docs, conversions run with the server defaults.
- Results are fetched with the first available target among presigned URLs (when artifact storage is enabled), zip archive and inline JSON. The `.dclx` archive is only available with the first two.
- When the result includes the JSON output, the **Document** tab renders the DoclingDocument with [`@docling/docling-components`](https://github.com/docling-project/docling-ts): every item as a box on the original page images (with a tooltip showing the parsed content), or as a list of parsed items next to their crops from the page. It can be filtered to text, tables or pictures. Page images come from the zip result, so they need "Include page images", a non-placeholder image mode and the zip delivery.
- "Open in viewer" opens the [DocLang viewer](https://doclang.ai/viewer/) in a new window and sends it the `.dclx` archive with `postMessage`, since zip and inline results have no URL the viewer could fetch. The viewer page is opened with `?source=opener`, answers `{type: "doclang-viewer:ready"}` to `window.opener` when it receives `{type: "doclang-viewer:ping"}`, and then receives `{type: "doclang-viewer:open", name, mimeType, buffer}` with the archive as an `ArrayBuffer`.
- The UI requests page images (`include_page_images`) and the `referenced` image mode by default, so the `.dclx` archive contains the page and picture images the viewer displays.
- With presigned URLs, downloads are plain links, but in-browser previews fetch the files from object storage. Allow the UI origin in the bucket CORS rules (`GET` with any header) for previews to work; otherwise the UI falls back to download buttons.

### Idle model unloading

Set `DOCLING_SERVE_IDLE_UNLOAD_SECONDS=300` (or `idle_unload_seconds: 300` in the config file) to release cached models after five idle minutes. The default `0` disables this feature. The timeout must be finite and nonnegative; positive values require the local engine because RQ and Ray models live in separate workers.

The timer starts after boot warm-up and resets when the last queued or running job finishes. Health probes and result polling do not reset it. Cleanup waits for all jobs, clears converter and chunker caches once per idle period, and logs RSS before and after. The next job loads its models normally; readiness stays available and downloaded model files are kept.

Cleanup collects Python cycles, releases already initialized PyTorch device caches, and asks the active allocator to return unused pages (mimalloc, glibc or macOS, where supported). RSS reduction depends on the allocator and platform, including mimalloc's thread-owned heaps. Live references, retained results, Python arenas and device contexts can keep memory resident; returning to the startup footprint is not guaranteed. Failed cleanup stages are logged and retried after another interval.

Cleanup runs on the server's event loop, the same as `GET /v1/clear/converters`. With large heaps, requests and health probes may stall briefly while caches are released.

To free memory as soon as the queue is empty, for example on a GPU shared with other processes, use a small timeout such as `0.1` or `0.5`. Cleanup still waits until no job is queued or running, so consecutive jobs in a batch keep their models loaded.

### Telemetry

THe following table describes the telemetry options for the Docling Serve app. Some deployment examples are available in [examples/OTEL.md](../examples/OTEL.md).

ENV | Default | Description |
|-----|---------|-------------|
| `DOCLING_SERVE_OTEL_ENABLE_METRICS` | true | Enable metrics collection. |
| `DOCLING_SERVE_OTEL_ENABLE_TRACES` | false | Enable trace collection. Requires a valid value for `OTEL_EXPORTER_OTLP_ENDPOINT`. |
| `DOCLING_SERVE_OTEL_ENABLE_PROMETHEUS` | true | Enable the Prometheus exporter and the `/metrics` endpoint on the API port. When `false`, `/metrics` is not registered and answers 404. |
| `DOCLING_SERVE_OTEL_ENABLE_OTLP_METRICS` | `false` | Enable OTLP metrics export. |
| `DOCLING_SERVE_OTEL_SERVICE_NAME` | docling-serve | Service identification. |
| `OTEL_EXPORTER_OTLP_ENDPOINT` |  | OTLP endpoint (for traces and optional metrics). |
| `DOCLING_SERVE_METRICS_PORT` | `None` | Enable serving /metrics endpoint on a separate port. |

