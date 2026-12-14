/**
 * Structured extraction: request and result types, and the submit call.
 *
 * The types mirror `ExtractSourcesRequest` and `ExtractDocumentResponse` of
 * `docling.datamodel.service`. `@docling/docling-client` (up to 2.158) does
 * not support extraction: it has no submit call, and its status parser
 * rejects `task_type: "extract"`, so its watch and result calls cannot follow
 * an extraction task either. This module calls the API with plain `fetch`.
 * Replace it with the client calls when the client supports extraction.
 */
import type {
  ConversionStatus,
  ErrorItem,
  PresignedUrlConvertResponse,
  TaskStatusResponse,
} from "@docling/docling-client";

import { apiBaseUrl, getApiKey, HttpError } from "./api";

/**
 * The result schema version that this UI reads. The server converts newer
 * results to this version, so a server upgrade does not break the UI.
 */
export const EXTRACTION_RESULT_VERSION = "1.0.0";
export const ACCEPT_EXTRACTION_VERSION_HEADER = "Accept-Extraction-Version";

export type JsonValue = null | boolean | number | string | JsonValue[] | { [key: string]: JsonValue };
export type JsonObject = { [key: string]: JsonValue };

export interface ExtractionSpec {
  json_schema?: JsonObject | null;
  native_template?: JsonObject | null;
  instructions?: string | null;
}

export type ExtractSource =
  | { kind: "http"; url: string }
  | { kind: "file"; filename: string; base64_string: string };

export type ExtractTarget = { kind: "inbody" } | { kind: "presigned_url" };

export interface ExtractRequest {
  extraction_spec: ExtractionSpec;
  sources: ExtractSource[];
  options?: Record<string, unknown>;
  target?: ExtractTarget;
}

export type ExtractionScope = { kind: "document" } | { kind: "page"; page_no: number };

export type ValidationStatus = "not_requested" | "not_run" | "passed" | "failed";

export interface InferenceMetadata {
  generation_time?: number;
  num_tokens?: number | null;
  input_tokens?: number | null;
  output_tokens?: number | null;
  stop_reason?: string;
}

export interface ExtractionItem {
  scope: ExtractionScope;
  extracted_data?: JsonObject | null;
  raw_text?: string | null;
  errors?: ErrorItem[];
  validation_status?: ValidationStatus;
  inference_metadata?: InferenceMetadata | null;
}

export interface ExtractionDocumentResult {
  version?: string;
  source_index: number;
  source_uri: string;
  filename: string;
  status: ConversionStatus;
  errors?: ErrorItem[];
  items?: ExtractionItem[];
}

export interface ExtractDocumentResponse {
  version?: string;
  documents: ExtractionDocumentResult[];
  processing_time: number;
  num_converted: number;
  num_succeeded: number;
  num_partially_succeeded?: number;
  num_failed: number;
}

/** What the result view shows, independent of how the server delivered it. */
export interface ExtractionOutcome {
  documents: ExtractionDocumentResult[];
  processingTime?: number;
  /** Download links of the result files, for the presigned URL delivery. */
  links?: { filename: string; url: string; expiresAt?: string | null }[];
}

/** Reads a local file as a base64 string, without the data URL prefix. */
export function fileToBase64(file: File, signal?: AbortSignal): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    const abort = () => {
      reader.abort();
      reject(new DOMException("Aborted", "AbortError"));
    };
    signal?.addEventListener("abort", abort, { once: true });
    reader.onload = () => {
      signal?.removeEventListener("abort", abort);
      const url = String(reader.result);
      resolve(url.slice(url.indexOf(",") + 1));
    };
    reader.onerror = () => {
      signal?.removeEventListener("abort", abort);
      reject(reader.error ?? new Error("Cannot read the file"));
    };
    reader.readAsDataURL(file);
  });
}

/** Turns a FastAPI error body into one readable message. */
export function errorDetail(body: unknown, fallback: string): string {
  if (!body || typeof body !== "object") return fallback;
  const detail = (body as { detail?: unknown }).detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    const lines = detail.map((entry) => {
      if (!entry || typeof entry !== "object") return String(entry);
      const { loc, msg } = entry as { loc?: unknown[]; msg?: string };
      const path = Array.isArray(loc) ? loc.filter((part) => part !== "body").join(".") : "";
      return path ? `${path}: ${msg ?? ""}` : (msg ?? "");
    });
    return lines.filter(Boolean).join("\n") || fallback;
  }
  if (detail && typeof detail === "object") {
    const message = (detail as { message?: unknown }).message;
    if (typeof message === "string") return message;
  }
  return fallback;
}

async function apiJson<T>(
  path: string,
  init: Omit<RequestInit, "headers"> & { headers?: Record<string, string> },
): Promise<T> {
  const apiKey = getApiKey();
  const headers: Record<string, string> = { Accept: "application/json", ...init.headers };
  if (apiKey) headers["X-Api-Key"] = apiKey;
  const response = await fetch(`${apiBaseUrl()}${path}`, { ...init, headers });
  if (!response.ok) {
    const fallback = `${response.status} ${response.statusText}`;
    let body: unknown = null;
    try {
      body = await response.json();
    } catch {
      // Not JSON; use the status line.
    }
    throw new HttpError(response.status, errorDetail(body, fallback));
  }
  return (await response.json()) as T;
}

/** Submits an extraction task. Returns its first status. */
export function submitExtract(request: ExtractRequest, signal?: AbortSignal): Promise<TaskStatusResponse> {
  return apiJson<TaskStatusResponse>("/v1/extract/source/async", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      [ACCEPT_EXTRACTION_VERSION_HEADER]: EXTRACTION_RESULT_VERSION,
    },
    body: JSON.stringify(request),
    signal,
  });
}

const DONE: ReadonlySet<string> = new Set(["success", "partial_success", "failure", "skipped"]);
const POLL_WAIT_SECONDS = 5;

/**
 * Yields the task status until the task ends. Uses the long-poll endpoint:
 * the server answers when the status changes or after `wait` seconds.
 */
export async function* watchTask(taskId: string, signal?: AbortSignal): AsyncGenerator<TaskStatusResponse> {
  const path = `/v1/status/poll/${encodeURIComponent(taskId)}?wait=${POLL_WAIT_SECONDS}`;
  while (true) {
    const status = await apiJson<TaskStatusResponse>(path, { signal });
    yield status;
    if (DONE.has(status.task_status)) return;
  }
}

/** Fetches the JSON result of a finished task. */
export function getTaskResult<T>(taskId: string, signal?: AbortSignal): Promise<T> {
  return apiJson<T>(`/v1/result/${encodeURIComponent(taskId)}`, { signal });
}

export function fromInBodyExtraction(response: ExtractDocumentResponse): ExtractionOutcome {
  return { documents: response.documents, processingTime: response.processing_time };
}

/**
 * Downloads the `*.extraction.json` file of each document. A document whose
 * file cannot be read keeps its status and errors, with no items.
 */
export async function fromPresignedExtraction(
  response: PresignedUrlConvertResponse,
  signal?: AbortSignal,
): Promise<ExtractionOutcome> {
  const links: NonNullable<ExtractionOutcome["links"]> = [];
  const documents = await Promise.all(
    response.documents.map(async (item): Promise<ExtractionDocumentResult> => {
      const fallback: ExtractionDocumentResult = {
        source_index: item.source_index,
        source_uri: item.source_uri,
        filename: item.filename,
        status: item.status,
        errors: item.errors,
        items: [],
      };
      // The client's ArtifactType does not list "extraction" yet.
      const artifact = item.artifacts.find((ref) => (ref.artifact_type as string) === "extraction");
      if (!artifact) return fallback;
      links.push({ filename: item.filename, url: artifact.uri, expiresAt: artifact.url_expires_at });
      try {
        const file = await fetch(artifact.uri, { signal });
        if (!file.ok) throw new Error(`${file.status} ${file.statusText}`);
        return (await file.json()) as ExtractionDocumentResult;
      } catch (error) {
        if (signal?.aborted) throw error;
        return {
          ...fallback,
          errors: [
            ...(item.errors ?? []),
            {
              component_type: "user_input",
              module_name: "ui",
              error_message: `Cannot download the result file: ${error instanceof Error ? error.message : String(error)}`,
            } as ErrorItem,
          ],
        };
      }
    }),
  );
  return { documents, processingTime: response.processing_time, links };
}

export function scopeLabel(scope: ExtractionScope): string {
  return scope.kind === "page" ? `Page ${scope.page_no}` : "Document";
}
