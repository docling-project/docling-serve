import type { DoclingJob, TaskStatusResponse } from "@docling/docling-client";
import { Copy, Link2, Play, RotateCcw, ScanSearch, Settings2, Sparkles, Square } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { toast } from "sonner";

import { DropOverlay, errorMessage, Progress, usePageFileDrop } from "@/components/ConvertView";
import { ExtractionResultView } from "@/components/ExtractionResultView";
import { FieldControl } from "@/components/FieldControl";
import { SchemaEditor } from "@/components/SchemaEditor";
import { type Source, SourceInput } from "@/components/SourceInput";
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { createClient } from "@/lib/api";
import {
  availableExtractionTargets,
  type Capabilities,
  type ExtractionCapabilities,
  type ExtractionTarget,
  TARGET_LABELS,
} from "@/lib/capabilities";
import {
  extractErrorMessage,
  type ExtractionOutcome,
  fromInBodyExtraction,
  fromPresignedExtraction,
} from "@/lib/extract";
import { editorFromFields, type EditorState, specFromEditor } from "@/lib/extractionEditor";
import { SCHEMA_TEMPLATES } from "@/lib/extractionSchema";
import { extractCurlSnippet, extractPythonSnippet, type ExtractRequestDescription } from "@/lib/extractSnippets";
import type { OptionValues } from "@/lib/options";
import type { FieldSpec } from "@/lib/schema";
import { cn } from "@/lib/utils";

/** One-click sources shown while no extraction has run yet. */
const EXAMPLES = [
  {
    url: "https://arxiv.org/pdf/2501.17887",
    title: "Docling technical report",
    template: "paper",
  },
  {
    url: "https://arxiv.org/pdf/2206.01062",
    title: "DocLayNet paper",
    template: "paper",
  },
];

// Options with their own control, not the generic one.
const PRESET_OPTION = "extraction_preset";
const CUSTOM_OPTION = "extraction_custom_config";

type RunState =
  | { phase: "idle" }
  | { phase: "running"; status?: TaskStatusResponse }
  | { phase: "done"; outcome: ExtractionOutcome; schema: ExtractRequestDescription["spec"]["json_schema"] }
  | { phase: "error"; message: string };

interface Props {
  capabilities: Capabilities | null;
  extraction: ExtractionCapabilities;
  /** Fields of `ExtractDocumentsOptions`, from the OpenAPI document. */
  fields: FieldSpec[];
}

function initialEditor(): EditorState {
  const invoice = SCHEMA_TEMPLATES.find((template) => template.id === "invoice");
  return editorFromFields(invoice ? invoice.build() : []);
}

export function ExtractView({ capabilities, extraction, fields }: Props) {
  const limits = extraction.input;
  const targets = availableExtractionTargets(capabilities);
  const defaults = useMemo(() => {
    const values: OptionValues = {};
    for (const field of fields) if (field.default !== undefined) values[field.name] = field.default;
    values[PRESET_OPTION] = extraction.presets.some((preset) => preset.id === "default") ? "default" : extraction.default;
    return values;
  }, [fields, extraction]);

  const [editor, setEditor] = useState<EditorState>(initialEditor);
  const [values, setValues] = useState<OptionValues>(defaults);
  const [source, setSource] = useState<Source | null>(null);
  const [target, setTarget] = useState<ExtractionTarget>(targets[0] ?? "inbody");
  const [run, setRun] = useState<RunState>({ phase: "idle" });
  const abort = useRef<AbortController | null>(null);

  useEffect(() => setValues(defaults), [defaults]);
  const dragging = usePageFileDrop((file) => setSource({ kind: "file", file }));

  const { spec, errors: specErrors } = specFromEditor(editor, limits);
  const options = extractOptions(fields, values, extraction);
  const errors = [...specErrors];
  if (options.extraction_output_mode === "schema_constrained" && spec && !spec.json_schema) {
    errors.push("The schema_constrained output mode needs a JSON Schema.");
  }
  const tooLarge =
    source?.kind === "file" && capabilities?.limits.max_file_size
      ? source.file.size > capabilities.limits.max_file_size
      : false;
  const zipSource = source && (source.kind === "file" ? source.file.name : source.url).toLowerCase().endsWith(".zip");
  if (zipSource) errors.push("Extraction does not accept ZIP archives.");
  const ready = source !== null && spec !== null && errors.length === 0 && !tooLarge;

  const description: ExtractRequestDescription | null =
    source && spec
      ? {
          source: source.kind === "file" ? { kind: "file", filename: source.file.name } : source,
          spec,
          options,
          target,
          apiKeyRequired: capabilities?.features.api_key_required ?? false,
        }
      : null;

  const extract = async () => {
    if (!source || !spec) return;
    const controller = new AbortController();
    abort.current = controller;
    const schema = spec.json_schema;
    setRun({ phase: "running" });

    try {
      const client = createClient();
      // The client sends a local file as a base64 `file` source: there is no multipart extract endpoint.
      const input = source.kind === "file" ? { data: source.file, filename: source.file.name } : source.url;
      const submit = { options, signal: controller.signal };
      const follow = async <T,>(job: DoclingJob<T>): Promise<T> => {
        let last: TaskStatusResponse = job.status;
        setRun({ phase: "running", status: last });
        for await (const status of job.watch({ signal: controller.signal })) {
          last = status;
          setRun({ phase: "running", status });
        }
        if (last.task_status === "failure") {
          throw new Error(last.failure?.message ?? last.error_message ?? "The extraction failed.");
        }
        return job.getResult({ signal: controller.signal });
      };

      // An explicit target: the client then does not try presigned first and fall back to in-body.
      const outcome: ExtractionOutcome =
        target === "presigned_url"
          ? await fromPresignedExtraction(
              await follow(await client.submitExtract(input, spec, { ...submit, target: { kind: "presigned_url" } })),
              controller.signal,
            )
          : fromInBodyExtraction(
              await follow(await client.submitExtract(input, spec, { ...submit, target: { kind: "inbody" } })),
            );
      setRun({ phase: "done", outcome, schema });
    } catch (error) {
      if (controller.signal.aborted) {
        setRun({ phase: "idle" });
        return;
      }
      setRun({ phase: "error", message: extractErrorMessage(error) ?? errorMessage(error) });
    } finally {
      abort.current = null;
    }
  };

  const copy = async (text: string, label: string) => {
    try {
      await navigator.clipboard.writeText(text);
      toast.success(`${label} copied to the clipboard`);
    } catch {
      toast.error("Could not access the clipboard");
    }
  };

  const running = run.phase === "running";
  const optionFields = fields.filter((field) => field.name !== PRESET_OPTION && field.name !== CUSTOM_OPTION);
  const customField = extraction.custom_config_option
    ? fields.find((field) => field.name === CUSTOM_OPTION)
    : undefined;

  return (
    <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[minmax(22rem,28rem)_minmax(0,1fr)]">
      {dragging && <DropOverlay title="Drop to extract" detail="The file becomes the input of the next extraction." />}
      <Card className="min-w-0 lg:sticky lg:top-20 lg:max-h-[calc(100vh-6rem)] lg:overflow-auto">
        <CardHeader>
          <CardTitle className="text-base">Input</CardTitle>
        </CardHeader>
        <CardContent className="space-y-5">
          <SourceInput source={source} onChange={setSource} maxFileSize={capabilities?.limits.max_file_size} />
          {limits && (
            <p className="-mt-3 text-xs text-muted-foreground">Extraction accepts: {limits.formats.join(", ")}</p>
          )}
          <Separator />
          <SchemaEditor value={editor} onChange={setEditor} limits={limits} />
          <Separator />
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold">Options</h3>
            <Button variant="ghost" size="sm" onClick={() => setValues(defaults)}>
              <RotateCcw className="size-3.5" /> Reset
            </Button>
          </div>
          <Accordion type="multiple" defaultValue={["model"]} className="rounded-lg border">
            <AccordionItem value="model" className="px-3">
              <AccordionTrigger className="text-sm">
                <span className="flex items-center gap-2">
                  <Sparkles className="size-4 text-brand" /> Model
                </span>
              </AccordionTrigger>
              <AccordionContent className="space-y-3">
                <PresetSelect
                  extraction={extraction}
                  value={String(values[PRESET_OPTION] ?? "default")}
                  disabled={customField !== undefined && values[CUSTOM_OPTION] != null}
                  onChange={(value) => setValues((current) => ({ ...current, [PRESET_OPTION]: value }))}
                />
                {customField && (
                  <FieldControl
                    field={customField}
                    value={values[CUSTOM_OPTION]}
                    onChange={(value) => setValues((current) => ({ ...current, [CUSTOM_OPTION]: value }))}
                  />
                )}
              </AccordionContent>
            </AccordionItem>
            <AccordionItem value="options" className="px-3">
              <AccordionTrigger className="text-sm">
                <span className="flex items-center gap-2">
                  <Settings2 className="size-4 text-muted-foreground" /> Other options
                </span>
              </AccordionTrigger>
              <AccordionContent className="space-y-4">
                {optionFields.map((field) => (
                  <FieldControl
                    key={field.name}
                    field={field}
                    value={values[field.name]}
                    onChange={(value) => setValues((current) => ({ ...current, [field.name]: value }))}
                  />
                ))}
              </AccordionContent>
            </AccordionItem>
          </Accordion>
          <Separator />
          <div className="space-y-1.5">
            <Label htmlFor="extract-target">Result delivery</Label>
            <Select value={target} onValueChange={(value) => setTarget(value as ExtractionTarget)}>
              <SelectTrigger id="extract-target" className="w-full">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {targets.map((item) => (
                  <SelectItem key={item} value={item}>
                    {TARGET_LABELS[item]}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          {source && errors.length > 0 && (
            <Alert variant="destructive">
              <AlertDescription>
                <ul className="list-disc space-y-0.5 pl-4 text-xs">
                  {errors.map((error) => (
                    <li key={error}>{error}</li>
                  ))}
                </ul>
              </AlertDescription>
            </Alert>
          )}
          <div className="flex gap-2">
            {running ? (
              <Button className="flex-1" variant="outline" onClick={() => abort.current?.abort()}>
                <Square className="size-4" /> Stop waiting
              </Button>
            ) : (
              <Button className="flex-1" disabled={!ready} onClick={() => void extract()}>
                <Play className="size-4" /> Extract
              </Button>
            )}
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              className="flex-1"
              disabled={!description}
              onClick={() => description && void copy(extractCurlSnippet(description), "curl command")}
            >
              <Copy className="size-3.5" /> Copy as curl
            </Button>
            <Button
              variant="outline"
              size="sm"
              className="flex-1"
              disabled={!description}
              onClick={() => description && void copy(extractPythonSnippet(description), "Python snippet")}
            >
              <Copy className="size-3.5" /> Copy as Python
            </Button>
          </div>
        </CardContent>
      </Card>

      <Card className="min-h-[60vh] min-w-0">
        <CardHeader>
          <CardTitle className="text-base">Result</CardTitle>
        </CardHeader>
        <CardContent>
          {run.phase === "idle" && (
            <EmptyState
              selected={source?.kind === "http" ? source.url : undefined}
              onPick={(example) => {
                setSource({ kind: "http", url: example.url });
                const template = SCHEMA_TEMPLATES.find((item) => item.id === example.template);
                if (template) setEditor((current) => editorFromFields(template.build(), current));
              }}
            />
          )}
          {run.phase === "running" && <Progress status={run.status} />}
          {run.phase === "error" && (
            <Alert variant="destructive">
              <AlertTitle>Extraction failed</AlertTitle>
              <AlertDescription className="whitespace-pre-wrap">{run.message}</AlertDescription>
            </Alert>
          )}
          {run.phase === "done" && <ExtractionResultView outcome={run.outcome} schema={run.schema} />}
        </CardContent>
      </Card>
    </div>
  );
}

/**
 * The options to send: only values that differ from the schema defaults. An
 * omitted preset resolves to the server default; a custom config replaces it.
 */
function extractOptions(
  fields: FieldSpec[],
  values: OptionValues,
  extraction: ExtractionCapabilities,
): OptionValues {
  const schemaDefaults = new Map(fields.map((field) => [field.name, field.default]));
  const options: OptionValues = {};
  for (const [name, value] of Object.entries(values)) {
    if (value === undefined || value === "" || value === null) continue;
    if (JSON.stringify(value) === JSON.stringify(schemaDefaults.get(name))) continue;
    options[name] = value;
  }
  if (options[PRESET_OPTION] === "default") delete options[PRESET_OPTION];
  if (!extraction.custom_config_option) delete options[CUSTOM_OPTION];
  if (options[CUSTOM_OPTION] != null) delete options[PRESET_OPTION];
  return options;
}

function PresetSelect({
  extraction,
  value,
  disabled,
  onChange,
}: {
  extraction: ExtractionCapabilities;
  value: string;
  disabled: boolean;
  onChange: (value: string) => void;
}) {
  const selected = extraction.presets.find((preset) => preset.id === value);
  return (
    <div className="space-y-1">
      <Label htmlFor="extraction-preset" className="text-sm font-medium">
        Preset
      </Label>
      <Select value={value} onValueChange={onChange} disabled={disabled}>
        <SelectTrigger id="extraction-preset" className="w-full">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {extraction.presets.map((preset) => (
            <SelectItem key={preset.id} value={preset.id}>
              <span>{preset.name}</span>
              {preset.source === "custom" && <span className="text-xs text-muted-foreground">custom</span>}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      {selected?.description && <p className="text-xs leading-relaxed text-muted-foreground">{selected.description}</p>}
    </div>
  );
}

function EmptyState({
  selected,
  onPick,
}: {
  selected?: string;
  onPick: (example: (typeof EXAMPLES)[number]) => void;
}) {
  return (
    <div className="flex min-h-[45vh] flex-col items-center justify-center gap-5 text-center text-muted-foreground">
      <ScanSearch className="size-10 text-brand-soft" />
      <p className="max-w-sm text-sm">
        Choose a document, describe the fields you want, and press <strong>Extract</strong>. The values show up
        here, with their validation against your schema.
      </p>
      <div className="w-full max-w-lg space-y-2">
        <p className="text-xs font-medium tracking-wide uppercase">Or try an example with the paper template</p>
        {EXAMPLES.map((example) => (
          <button
            key={example.url}
            type="button"
            onClick={() => onPick(example)}
            aria-pressed={selected === example.url}
            className={cn(
              "flex w-full items-center gap-3 rounded-lg border p-3 text-left transition-colors hover:border-brand/60 hover:bg-muted",
              selected === example.url && "border-primary bg-accent",
            )}
          >
            <Link2 className="size-4 shrink-0 text-brand" />
            <span className="min-w-0">
              <span className="block truncate text-sm font-medium text-foreground">{example.title}</span>
              <span className="block truncate font-mono text-xs">{example.url}</span>
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
