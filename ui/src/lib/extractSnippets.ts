import { apiBaseUrl } from "./api";
import { ACCEPT_DOCLING_EXTRACTION_VERSION_HEADER, EXTRACTION_RESULT_VERSION, type ExtractionSpec } from "./extract";
import { pythonLiteral, shellQuote } from "./snippets";

export interface ExtractRequestDescription {
  source: { kind: "file"; filename: string } | { kind: "http"; url: string };
  spec: ExtractionSpec;
  options: Record<string, unknown>;
  target: string;
  apiKeyRequired: boolean;
}

const FILE_PLACEHOLDER = "__DOCLING_FILE_BASE64__";

function body(request: ExtractRequestDescription): Record<string, unknown> {
  const source =
    request.source.kind === "http"
      ? { kind: "http", url: request.source.url }
      : { kind: "file", filename: request.source.filename, base64_string: FILE_PLACEHOLDER };
  const payload: Record<string, unknown> = { extraction_spec: request.spec, sources: [source] };
  if (Object.keys(request.options).length > 0) payload.options = request.options;
  payload.target = { kind: request.target };
  return payload;
}

/** Escapes text for an unquoted shell heredoc, where $, ` and \ are special. */
function heredocEscape(text: string): string {
  return text.replace(/[\\$`]/g, (char) => `\\${char}`);
}

export function extractCurlSnippet(request: ExtractRequestDescription): string {
  const base = apiBaseUrl();
  const headers = [
    "  -H 'Content-Type: application/json'",
    `  -H '${ACCEPT_DOCLING_EXTRACTION_VERSION_HEADER}: ${EXTRACTION_RESULT_VERSION}'`,
    // Double quotes: the shell must expand the variable to the key.
    ...(request.apiKeyRequired ? ['  -H "X-Api-Key: $DOCLING_SERVE_API_KEY"'] : []),
  ];
  const auth = request.apiKeyRequired ? ' -H "X-Api-Key: $DOCLING_SERVE_API_KEY"' : "";
  const follow = [
    "",
    "# The answer has a task_id. Wait for the task, then get the result:",
    `# curl${auth} ${shellQuote(`${base}/v1/status/poll/TASK_ID`)}`,
    `# curl${auth} ${shellQuote(`${base}/v1/result/TASK_ID`)}`,
  ].join("\n");
  const json = JSON.stringify(body(request), null, 2);
  const url = shellQuote(`${base}/v1/extract/source/async`);

  if (request.source.kind === "file") {
    // The file goes in the JSON body as base64: there is no multipart extract endpoint.
    const filled = heredocEscape(json).replace(
      FILE_PLACEHOLDER,
      `$(base64 < ${shellQuote(request.source.filename)} | tr -d '\\n')`,
    );
    return [`curl -X POST ${url} \\`, ...headers.map((line) => `${line} \\`), "  -d @- <<EOF", filled, "EOF", follow].join(
      "\n",
    );
  }
  return [`curl -X POST ${url}`, ...headers, `  -d ${shellQuote(json)}`].join(" \\\n") + `\n${follow}`;
}

export function extractPythonSnippet(request: ExtractRequestDescription): string {
  const base = apiBaseUrl();
  const headers = request.apiKeyRequired
    ? `headers = {\n    "X-Api-Key": os.environ["DOCLING_SERVE_API_KEY"],\n    "${ACCEPT_DOCLING_EXTRACTION_VERSION_HEADER}": "${EXTRACTION_RESULT_VERSION}",\n}`
    : `headers = {"${ACCEPT_DOCLING_EXTRACTION_VERSION_HEADER}": "${EXTRACTION_RESULT_VERSION}"}`;
  const payload = body(request);
  const fileRead =
    request.source.kind === "file"
      ? `with open(${JSON.stringify(request.source.filename)}, "rb") as f:\n    file_base64 = base64.b64encode(f.read()).decode()\n\n`
      : "";
  const literal = pythonLiteral(payload).replace(JSON.stringify(FILE_PLACEHOLDER), "file_base64");

  return `import ${request.source.kind === "file" ? "base64\nimport " : ""}json
import os
import time

import httpx

base_url = ${JSON.stringify(base)}
${headers}

${fileRead}payload = ${literal}

with httpx.Client(base_url=base_url, headers=headers, timeout=60) as client:
    response = client.post("/v1/extract/source/async", json=payload)
    response.raise_for_status()
    task_id = response.json()["task_id"]
    while True:
        status = client.get(f"/v1/status/poll/{task_id}").json()
        if status["task_status"] in ("success", "partial_success", "failure"):
            break
        time.sleep(2)
    result = client.get(f"/v1/result/{task_id}").json()

for document in result.get("documents", []):
    for item in document.get("items", []):
        print(document["filename"], item["scope"], item.get("validation_status"))
        print(json.dumps(item.get("extracted_data"), indent=2))
`;
}
