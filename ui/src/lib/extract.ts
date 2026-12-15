/**
 * Structured extraction: the types the UI uses, and the mapping of a task
 * result to what the result view shows.
 *
 * The request, the status watch and the result fetch go through
 * `@docling/docling-client` (`submitExtract` and `DoclingJob`). The client
 * sends the `Accept-Docling-Extraction-Version` header on each request, so
 * the server returns results in the version that these types describe.
 */
import {
  DoclingHttpError,
  type ErrorItem,
  type ExtractDocumentResponse,
  type ExtractionDocumentResult,
  type ExtractionScope,
  type ExtractionValidationStatus,
  type JsonValue,
  type PresignedUrlConvertResponse,
  selectExtractionArtifact,
} from "@docling/docling-client";

export { ACCEPT_DOCLING_EXTRACTION_VERSION_HEADER, EXTRACTION_RESULT_VERSION } from "@docling/docling-client";
export type {
  ExtractDocumentResponse,
  ExtractionDocumentResult,
  ExtractionItem,
  ExtractionScope,
  ExtractionSpec,
  JsonValue,
} from "@docling/docling-client";

export type JsonObject = { [key: string]: JsonValue };
export type ValidationStatus = ExtractionValidationStatus;

/** What the result view shows, independent of how the server delivered it. */
export interface ExtractionOutcome {
  documents: ExtractionDocumentResult[];
  processingTime?: number;
  /** Download links of the result files, for the presigned URL delivery. */
  links?: { filename: string; url: string; expiresAt?: string | null }[];
}

/** Turns a FastAPI error body (`detail` as text, a list of field errors, or an object) into one message. */
export function errorDetail(body: unknown): string | null {
  if (!body || typeof body !== "object") return null;
  const detail = (body as { detail?: unknown }).detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    const lines = detail.map((entry) => {
      if (!entry || typeof entry !== "object") return String(entry);
      const { loc, msg } = entry as { loc?: unknown[]; msg?: string };
      const path = Array.isArray(loc) ? loc.filter((part) => part !== "body").join(".") : "";
      return path ? `${path}: ${msg ?? ""}` : (msg ?? "");
    });
    return lines.filter(Boolean).join("\n") || null;
  }
  if (detail && typeof detail === "object") {
    const message = (detail as { message?: unknown }).message;
    if (typeof message === "string") return message;
  }
  return null;
}

/**
 * The message for a failed request. The client's own message has the method,
 * the URL and the raw body; the UI shows only the server's explanation.
 */
export function extractErrorMessage(error: unknown): string | null {
  if (!(error instanceof DoclingHttpError) || error.status === 401) return null;
  const detail = errorDetail(error.body);
  return detail ? `The server rejected the request (HTTP ${error.status}): ${detail}` : null;
}

export function fromInBodyExtraction(response: ExtractDocumentResponse): ExtractionOutcome {
  return { documents: response.documents, processingTime: response.processing_time };
}

/**
 * Downloads the `*.extraction.json` file of each document. A document whose
 * file cannot be read keeps its status and errors, with no items.
 *
 * The browser downloads the file, as the Convert tab does for presigned
 * results, so the storage needs the same CORS rule.
 */
export async function fromPresignedExtraction(
  response: PresignedUrlConvertResponse,
  signal?: AbortSignal,
): Promise<ExtractionOutcome> {
  const links: NonNullable<ExtractionOutcome["links"]> = [];
  const documents = await Promise.all(
    response.documents.map(async (item): Promise<ExtractionDocumentResult> => {
      const fallback: ExtractionDocumentResult = {
        version: "",
        source_index: item.source_index,
        source_uri: item.source_uri,
        filename: item.filename,
        status: item.status,
        errors: item.errors ?? [],
        items: [],
      };
      const artifact = selectExtractionArtifact(item);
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
            ...fallback.errors,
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
