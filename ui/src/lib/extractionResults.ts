/** Helpers that turn extraction results into rows, cells and CSV. */
import type { ExtractionDocumentResult, ExtractionItem, JsonObject, JsonValue, ValidationStatus } from "./extract";
import { scopeLabel } from "./extract";

export interface Column {
  name: string;
  required: boolean;
  /** False for a key that the model returned but the schema does not have. */
  inSchema: boolean;
}

/**
 * The top-level fields in schema order, then any other key that an item has.
 * Without a schema (native template only), the keys of the items.
 */
export function resultColumns(schema: JsonObject | null | undefined, items: ExtractionItem[]): Column[] {
  const columns: Column[] = [];
  const seen = new Set<string>();
  const properties = schema?.properties;
  const required = Array.isArray(schema?.required) ? schema.required : [];
  if (properties && typeof properties === "object" && !Array.isArray(properties)) {
    for (const name of Object.keys(properties)) {
      columns.push({ name, required: required.includes(name), inSchema: true });
      seen.add(name);
    }
  }
  for (const item of items) {
    for (const name of Object.keys(item.extracted_data ?? {})) {
      if (seen.has(name)) continue;
      seen.add(name);
      columns.push({ name, required: false, inSchema: !schema });
    }
  }
  return columns;
}

export function isMissing(value: JsonValue | undefined): boolean {
  return value === undefined || value === null || value === "";
}

/** A short one-line text for a value, for table cells and CSV. */
export function cellText(value: JsonValue | undefined): string {
  if (value === undefined || value === null) return "";
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  return JSON.stringify(value);
}

export const VALIDATION_LABELS: Record<ValidationStatus, string> = {
  passed: "schema passed",
  failed: "schema failed",
  not_run: "not validated",
  not_requested: "no schema",
};

export function validationCounts(items: ExtractionItem[]): Partial<Record<ValidationStatus, number>> {
  const counts: Partial<Record<ValidationStatus, number>> = {};
  for (const item of items) {
    const status = item.validation_status ?? "not_requested";
    counts[status] = (counts[status] ?? 0) + 1;
  }
  return counts;
}

function csvCell(text: string): string {
  return /[",\n\r]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

/** One row per document item: file, scope, status, validation, then each field. */
export function toCsv(documents: ExtractionDocumentResult[], schema: JsonObject | null | undefined): string {
  const items = documents.flatMap((document) => document.items ?? []);
  const columns = resultColumns(schema, items);
  const header = ["file", "scope", "status", "validation", ...columns.map((column) => column.name)];
  const rows = documents.flatMap((document) =>
    (document.items ?? []).map((item) => [
      document.filename,
      scopeLabel(item.scope),
      document.status,
      item.validation_status ?? "not_requested",
      ...columns.map((column) => cellText(item.extracted_data?.[column.name])),
    ]),
  );
  return [header, ...rows].map((row) => row.map(csvCell).join(",")).join("\r\n");
}
