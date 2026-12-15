import { AlertTriangle, Clock, Copy, ExternalLink, FileJson, Sheet } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { JsonTree } from "@/components/JsonTree";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  type ExtractionDocumentResult,
  type ExtractionItem,
  type ExtractionOutcome,
  type JsonObject,
  type JsonValue,
  scopeLabel,
  type ValidationStatus,
} from "@/lib/extract";
import {
  cellText,
  type Column,
  isMissing,
  resultColumns,
  toCsv,
  VALIDATION_LABELS,
  validationCounts,
} from "@/lib/extractionResults";
import { downloadBytes } from "@/lib/results";
import { cn } from "@/lib/utils";

interface Props {
  outcome: ExtractionOutcome;
  /** The JSON Schema of the request: it gives the field order and the required fields. */
  schema?: JsonObject | null;
}

const VALIDATION_STYLES: Record<ValidationStatus, string> = {
  passed: "border-success/50 text-success",
  failed: "border-destructive/50 text-destructive",
  not_run: "border-warning/50 text-warning",
  not_requested: "text-muted-foreground",
};

export function ValidationBadge({ status }: { status: ValidationStatus | undefined }) {
  const value = status ?? "not_requested";
  return (
    <Badge variant="outline" className={VALIDATION_STYLES[value]}>
      {VALIDATION_LABELS[value]}
    </Badge>
  );
}

const encoder = new TextEncoder();

function stemOf(filename: string): string {
  return filename.replace(/\.[^.]+$/, "") || "extraction";
}

/** Extracted fields per document and per page, with their validation status. */
export function ExtractionResultView({ outcome, schema }: Props) {
  const [documentIndex, setDocumentIndex] = useState(0);
  const document = outcome.documents[documentIndex];

  if (!document) {
    return (
      <Alert>
        <AlertTriangle className="size-4" />
        <AlertTitle>No documents in the result</AlertTitle>
      </Alert>
    );
  }

  const copyJson = async () => {
    try {
      await navigator.clipboard.writeText(JSON.stringify(document, null, 2));
      toast.success("JSON copied to the clipboard");
    } catch {
      toast.error("Could not access the clipboard");
    }
  };
  const many = outcome.documents.length > 1;

  return (
    <div className="space-y-4">
      {many && (
        <div className="flex flex-wrap gap-1.5">
          {outcome.documents.map((doc, index) => (
            <Button
              key={`${doc.source_index}-${doc.filename}`}
              size="sm"
              variant={index === documentIndex ? "default" : "outline"}
              onClick={() => setDocumentIndex(index)}
            >
              {doc.filename}
            </Button>
          ))}
        </div>
      )}

      <DocumentSummary document={document} processingTime={outcome.processingTime} />

      <div className="flex flex-wrap gap-2">
        <Button variant="outline" size="sm" onClick={() => void copyJson()}>
          <Copy className="size-3.5" /> Copy JSON
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={() =>
            downloadBytes(
              encoder.encode(JSON.stringify(many ? outcome.documents : document, null, 2)),
              many ? "extraction.json" : `${stemOf(document.filename)}.extraction.json`,
              "application/json",
            )
          }
        >
          <FileJson className="size-3.5" /> Download JSON
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={() =>
            downloadBytes(
              encoder.encode(toCsv(outcome.documents, schema)),
              many ? "extraction.csv" : `${stemOf(document.filename)}.extraction.csv`,
              "text/csv",
            )
          }
        >
          <Sheet className="size-3.5" /> Download CSV
        </Button>
        {outcome.links
          ?.filter((link) => link.filename === document.filename)
          .map((link) => (
            <Button key={link.url} variant="outline" size="sm" asChild>
              <a href={link.url} target="_blank" rel="noopener noreferrer">
                <ExternalLink className="size-3.5" /> Stored result file
              </a>
            </Button>
          ))}
      </div>

      <DocumentBody key={documentIndex} document={document} schema={schema} />
    </div>
  );
}

function DocumentSummary({
  document,
  processingTime,
}: {
  document: ExtractionDocumentResult;
  processingTime?: number;
}) {
  const items = document.items ?? [];
  const counts = validationCounts(items);
  const statusVariant =
    document.status === "success" ? "default" : document.status === "failure" ? "destructive" : "secondary";
  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center gap-2">
        <span className="font-semibold break-all">{document.filename}</span>
        <Badge variant={statusVariant}>{document.status}</Badge>
        {(Object.entries(counts) as [ValidationStatus, number][]).map(([status, count]) => (
          <Badge key={status} variant="outline" className={VALIDATION_STYLES[status]}>
            {items.length > 1 ? `${count} × ` : ""}
            {VALIDATION_LABELS[status]}
          </Badge>
        ))}
        {processingTime !== undefined && (
          <span className="flex items-center gap-1 text-xs text-muted-foreground">
            <Clock className="size-3" /> {processingTime.toFixed(1)} s
          </span>
        )}
      </div>
      <ErrorList errors={document.errors} />
    </div>
  );
}

function ErrorList({ errors }: { errors?: ExtractionDocumentResult["errors"] }) {
  if (!errors || errors.length === 0) return null;
  return (
    <Alert variant="destructive">
      <AlertTriangle className="size-4" />
      <AlertTitle>Errors</AlertTitle>
      <AlertDescription>
        <ul className="list-disc space-y-0.5 pl-4 text-xs">
          {errors.map((error, index) => (
            <li key={index}>
              {error.page_no ? `Page ${error.page_no}: ` : ""}
              {error.error_message}
            </li>
          ))}
        </ul>
      </AlertDescription>
    </Alert>
  );
}

function DocumentBody({ document, schema }: { document: ExtractionDocumentResult; schema?: JsonObject | null }) {
  const items = document.items ?? [];
  const [itemIndex, setItemIndex] = useState(0);
  const [tab, setTab] = useState(items.length > 1 ? "grid" : "fields");
  const columns = resultColumns(schema, items);
  const hasRaw = items.some((item) => item.raw_text);

  if (items.length === 0) {
    return (
      <Alert>
        <AlertTriangle className="size-4" />
        <AlertTitle>No extracted values</AlertTitle>
        <AlertDescription>The server returned no items for this document. See the errors above.</AlertDescription>
      </Alert>
    );
  }

  const item = items[Math.min(itemIndex, items.length - 1)];

  return (
    <Tabs value={tab} onValueChange={setTab}>
      <TabsList className="h-auto flex-wrap justify-start">
        {items.length > 1 && <TabsTrigger value="grid">All pages</TabsTrigger>}
        <TabsTrigger value="fields">Fields</TabsTrigger>
        <TabsTrigger value="json">JSON</TabsTrigger>
        {hasRaw && <TabsTrigger value="raw">Raw answer</TabsTrigger>}
      </TabsList>

      {items.length > 1 && (
        <TabsContent value="grid" className="mt-3">
          <ItemGrid
            items={items}
            columns={columns}
            selected={itemIndex}
            onSelect={(index) => {
              setItemIndex(index);
              setTab("fields");
            }}
          />
        </TabsContent>
      )}

      <TabsContent value="fields" className="mt-3 space-y-3">
        {items.length > 1 && <ItemPicker items={items} selected={itemIndex} onSelect={setItemIndex} />}
        <ItemFields item={item} columns={columns} />
      </TabsContent>

      <TabsContent value="json" className="mt-3">
        <div className="max-h-[70vh] overflow-auto rounded-md border p-3">
          <JsonTree value={document} openDepth={4} />
        </div>
      </TabsContent>

      {hasRaw && (
        <TabsContent value="raw" className="mt-3 space-y-3">
          {items
            .filter((entry) => entry.raw_text)
            .map((entry, index) => (
              <div key={index} className="space-y-1">
                <p className="text-xs font-medium text-muted-foreground">{scopeLabel(entry.scope)}</p>
                <pre className="max-h-80 overflow-auto rounded-md border bg-muted p-3 font-mono text-xs whitespace-pre-wrap">
                  {entry.raw_text}
                </pre>
              </div>
            ))}
        </TabsContent>
      )}
    </Tabs>
  );
}

function ItemPicker({
  items,
  selected,
  onSelect,
}: {
  items: ExtractionItem[];
  selected: number;
  onSelect: (index: number) => void;
}) {
  return (
    <div className="flex flex-wrap gap-1">
      {items.map((item, index) => (
        <button
          key={index}
          type="button"
          aria-pressed={index === selected}
          onClick={() => onSelect(index)}
          className={cn(
            "rounded-md border px-2 py-0.5 text-xs transition-colors hover:bg-muted",
            index === selected && "border-primary bg-accent",
            item.validation_status === "failed" && "text-destructive",
            item.validation_status === "not_run" && "text-warning",
          )}
        >
          {scopeLabel(item.scope)}
        </button>
      ))}
    </div>
  );
}

function ItemFields({ item, columns }: { item: ExtractionItem; columns: Column[] }) {
  const data = item.extracted_data ?? {};
  const meta = item.inference_metadata;
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
        <span className="font-medium text-foreground">{scopeLabel(item.scope)}</span>
        <ValidationBadge status={item.validation_status} />
        {meta && meta.generation_time !== undefined && meta.generation_time >= 0 && (
          <span>{meta.generation_time.toFixed(1)} s</span>
        )}
        {meta?.input_tokens != null && <span>{meta.input_tokens} tokens in</span>}
        {meta?.output_tokens != null && <span>{meta.output_tokens} tokens out</span>}
        {meta?.stop_reason && meta.stop_reason !== "unspecified" && <span>stop: {meta.stop_reason}</span>}
      </div>

      {item.extracted_data == null ? (
        <Alert>
          <AlertTriangle className="size-4" />
          <AlertTitle>No values for this item</AlertTitle>
          <AlertDescription>
            {item.raw_text ? "The model answer could not be read as JSON. See the raw answer." : "The model returned no data."}
          </AlertDescription>
        </Alert>
      ) : (
        <div className="overflow-x-auto rounded-md border">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b bg-muted/60 text-left text-xs text-muted-foreground">
                <th className="px-3 py-2 font-medium">Field</th>
                <th className="px-3 py-2 font-medium">Value</th>
              </tr>
            </thead>
            <tbody>
              {columns.map((column) => {
                const value = data[column.name];
                const missing = column.required && isMissing(value);
                return (
                  <tr key={column.name} className={cn("border-b last:border-0 align-top", missing && "bg-destructive/10")}>
                    <td className="px-3 py-2 font-mono text-xs whitespace-nowrap">
                      {column.name}
                      {column.required && <span className="text-brand">*</span>}
                      {!column.inSchema && (
                        <span className="ml-1 font-sans text-[11px] text-muted-foreground">(not in schema)</span>
                      )}
                    </td>
                    <td className="px-3 py-2">
                      {missing ? (
                        <span className="text-xs text-destructive">missing</span>
                      ) : (
                        <ValueView value={value} />
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      <ErrorList errors={item.errors} />
    </div>
  );
}

function isRecord(value: JsonValue | undefined): value is JsonObject {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

/** Scalars as text, arrays of objects as a small table, other values as a JSON tree. */
function ValueView({ value }: { value: JsonValue | undefined }) {
  if (value === undefined || value === null) return <span className="text-xs text-muted-foreground">null</span>;
  if (typeof value !== "object") return <span className="break-words">{cellText(value)}</span>;
  if (Array.isArray(value) && value.length > 0 && value.every(isRecord)) {
    const keys = [...new Set(value.flatMap((row) => Object.keys(row)))];
    return (
      <div className="overflow-x-auto">
        <table className="text-xs">
          <thead>
            <tr className="text-left text-muted-foreground">
              {keys.map((key) => (
                <th key={key} className="pr-3 pb-1 font-mono font-medium">
                  {key}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {value.map((row, index) => (
              <tr key={index} className="border-t">
                {keys.map((key) => (
                  <td key={key} className="py-1 pr-3">
                    {cellText(row[key])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }
  if (Array.isArray(value) && value.every((entry) => entry === null || typeof entry !== "object")) {
    return (
      <div className="flex flex-wrap gap-1">
        {value.map((entry, index) => (
          <Badge key={index} variant="secondary" className="font-normal">
            {cellText(entry)}
          </Badge>
        ))}
      </div>
    );
  }
  return <JsonTree value={value} openDepth={2} />;
}

function ItemGrid({
  items,
  columns,
  selected,
  onSelect,
}: {
  items: ExtractionItem[];
  columns: Column[];
  selected: number;
  onSelect: (index: number) => void;
}) {
  return (
    <div className="space-y-2">
      <div className="max-h-[70vh] overflow-auto rounded-md border">
        <table className="w-full text-xs">
          <thead className="sticky top-0 bg-muted">
            <tr className="text-left text-muted-foreground">
              <th className="px-2 py-2 font-medium">Scope</th>
              <th className="px-2 py-2 font-medium">Validation</th>
              {columns.map((column) => (
                <th key={column.name} className="px-2 py-2 font-mono font-medium whitespace-nowrap">
                  {column.name}
                  {column.required && <span className="text-brand">*</span>}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {items.map((item, index) => (
              <tr
                key={index}
                onClick={() => onSelect(index)}
                className={cn("cursor-pointer border-t hover:bg-muted/60", index === selected && "bg-accent")}
              >
                <td className="px-2 py-1.5 whitespace-nowrap">{scopeLabel(item.scope)}</td>
                <td className="px-2 py-1.5">
                  <ValidationBadge status={item.validation_status} />
                </td>
                {columns.map((column) => {
                  const value = item.extracted_data?.[column.name];
                  const missing = column.required && isMissing(value);
                  const text = cellText(value);
                  return (
                    <td
                      key={column.name}
                      title={text}
                      className={cn("max-w-48 truncate px-2 py-1.5", missing && "bg-destructive/10 text-destructive")}
                    >
                      {missing ? "—" : text}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-muted-foreground">
        Select a row to see its fields. A red cell is a required field without a value.
      </p>
    </div>
  );
}

