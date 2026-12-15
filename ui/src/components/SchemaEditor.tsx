import {
  Asterisk,
  Bookmark,
  ChevronDown,
  ChevronRight,
  ChevronUp,
  ListPlus,
  Lock,
  Plus,
  Trash2,
} from "lucide-react";
import { useState } from "react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectLabel,
  SelectSeparator,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import type { ExtractionInputCapabilities } from "@/lib/capabilities";
import {
  type EditorState,
  type EditorView,
  editorFromFields,
  withFields,
  withSchemaText,
} from "@/lib/extractionEditor";
import {
  emptyField,
  FIELD_TYPES,
  type FieldDef,
  type FieldType,
  fieldProblems,
  ITEM_TYPES,
  type ItemType,
  measure,
  SCHEMA_TEMPLATES,
  STRING_FORMATS,
} from "@/lib/extractionSchema";
import { cn } from "@/lib/utils";

interface Props {
  value: EditorState;
  onChange: (value: EditorState) => void;
  /** The server's extraction input policy; hides inputs that it rejects. */
  limits?: ExtractionInputCapabilities;
}

const NO_FORMAT = "__none__";
const MAX_NESTING = 4;

/** The "what to extract" editor: fields, JSON Schema, native template and instructions. */
export function SchemaEditor({ value, onChange, limits }: Props) {
  const allowTemplate = limits?.allow_native_template ?? false;
  const allowInstructions = limits?.allow_instructions ?? true;
  const problems = new Map(fieldProblems(value.fields).map((problem) => [problem.id, problem.message]));

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <div className="flex items-center justify-between gap-2">
          <Label className="text-sm font-semibold">What to extract</Label>
          <SchemaLibrary value={value} onChange={onChange} />
        </div>
        <Tabs
          value={value.view}
          onValueChange={(view) => onChange({ ...value, view: view as EditorView })}
        >
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="fields">Fields</TabsTrigger>
            <TabsTrigger value="json">JSON Schema</TabsTrigger>
          </TabsList>
          <TabsContent value="fields" className="pt-2">
            {value.fieldsBlocked ? (
              <Alert>
                <Lock className="size-4" />
                <AlertDescription className="text-xs">
                  {value.fieldsBlocked} Edit the schema in the JSON Schema view.
                </AlertDescription>
              </Alert>
            ) : (
              <FieldList
                fields={value.fields}
                problems={problems}
                depth={0}
                onChange={(fields) => onChange(withFields(value, fields))}
              />
            )}
          </TabsContent>
          <TabsContent value="json" className="pt-2">
            <SchemaText value={value} onChange={onChange} limits={limits} />
          </TabsContent>
        </Tabs>
      </div>

      {allowTemplate && (
        <div className="space-y-2">
          <div className="flex items-center justify-between gap-3">
            <Label htmlFor="native-template" className="text-sm font-medium">
              Native template
            </Label>
            <Switch
              id="native-template"
              checked={value.templateEnabled}
              onCheckedChange={(checked) => onChange({ ...value, templateEnabled: checked })}
            />
          </div>
          {value.templateEnabled && (
            <>
              <Textarea
                aria-label="Native template"
                className="min-h-24 font-mono text-xs"
                placeholder='{"total": "number", "invoice_number": "verbatim-string"}'
                value={value.templateText}
                onChange={(event) => onChange({ ...value, templateText: event.target.value })}
              />
              <p className="text-xs text-muted-foreground">
                The model gets this template as is, in the format of the preset's model (NuExtract). The JSON
                Schema still validates the output.
              </p>
            </>
          )}
        </div>
      )}

      {allowInstructions && (
        <div className="space-y-1.5">
          <div className="flex items-center justify-between gap-2">
            <Label htmlFor="extraction-instructions" className="text-sm font-medium">
              Instructions
            </Label>
            {limits && (
              <span
                className={cn(
                  "text-xs text-muted-foreground",
                  value.instructions.trim().length > limits.max_instructions_length && "text-destructive",
                )}
              >
                {value.instructions.trim().length} / {limits.max_instructions_length}
              </span>
            )}
          </div>
          <Textarea
            id="extraction-instructions"
            className="min-h-16 text-sm"
            placeholder="Optional guidance for the model, for example: amounts are in EUR."
            value={value.instructions}
            onChange={(event) => onChange({ ...value, instructions: event.target.value })}
          />
        </div>
      )}
    </div>
  );
}

function SchemaText({ value, onChange, limits }: Props) {
  let parseError: string | null = null;
  let shape: ReturnType<typeof measure> | null = null;
  if (value.schemaText.trim()) {
    try {
      shape = measure(JSON.parse(value.schemaText));
    } catch (error) {
      parseError = error instanceof Error ? error.message : String(error);
    }
  }
  return (
    <div className="space-y-1">
      <Textarea
        aria-label="JSON Schema"
        spellCheck={false}
        className="min-h-64 font-mono text-xs"
        placeholder='{"type": "object", "properties": {"total": {"type": "number"}}}'
        value={value.schemaText}
        onChange={(event) => onChange(withSchemaText(value, event.target.value))}
      />
      {parseError ? (
        <p className="text-xs text-destructive">Invalid JSON: {parseError}</p>
      ) : (
        shape && (
          <p className="text-xs text-muted-foreground">
            {shape.size.toLocaleString()} bytes · {shape.keys} keys · depth {shape.depth}
            {limits &&
              ` (server maximum ${limits.max_schema_size.toLocaleString()} bytes · ${limits.max_schema_keys} keys · depth ${limits.max_schema_depth})`}
          </p>
        )
      )}
    </div>
  );
}

function FieldList({
  fields,
  problems,
  depth,
  onChange,
}: {
  fields: FieldDef[];
  problems: Map<string, string>;
  depth: number;
  onChange: (fields: FieldDef[]) => void;
}) {
  const update = (index: number, field: FieldDef) => onChange(fields.map((f, i) => (i === index ? field : f)));
  const move = (index: number, delta: number) => {
    const next = [...fields];
    const [item] = next.splice(index, 1);
    next.splice(index + delta, 0, item);
    onChange(next);
  };
  const add = () => onChange([...fields, emptyField()]);

  return (
    <div className={cn("space-y-1.5", depth > 0 && "border-l-2 border-accent pl-3")}>
      {fields.length === 0 && depth === 0 && (
        <p className="rounded-md border border-dashed p-3 text-center text-xs text-muted-foreground">
          No fields yet. Add one, or start from a template.
        </p>
      )}
      {fields.map((field, index) => (
        <FieldRow
          key={field.id}
          field={field}
          problems={problems}
          depth={depth}
          first={index === 0}
          last={index === fields.length - 1}
          onChange={(next) => update(index, next)}
          onMove={(delta) => move(index, delta)}
          onRemove={() => onChange(fields.filter((_, i) => i !== index))}
        />
      ))}
      <Button variant="ghost" size="xs" onClick={add} className="text-primary">
        <Plus /> {depth === 0 ? "Add field" : "Add sub-field"}
      </Button>
    </div>
  );
}

function typeLabel(type: FieldType | ItemType): string {
  return type === "enum" ? "one of" : type;
}

function FieldRow({
  field,
  problems,
  depth,
  first,
  last,
  onChange,
  onMove,
  onRemove,
}: {
  field: FieldDef;
  problems: Map<string, string>;
  depth: number;
  first: boolean;
  last: boolean;
  onChange: (field: FieldDef) => void;
  onMove: (delta: number) => void;
  onRemove: () => void;
}) {
  const [open, setOpen] = useState(false);
  const problem = problems.get(field.id);
  const set = (patch: Partial<FieldDef>) => onChange({ ...field, ...patch });
  const isArray = field.type === "array";
  const scalar: ItemType | FieldType = isArray ? field.itemType : field.type;
  const hasChildren = field.type === "object" || (isArray && field.itemType === "object");
  const canNest = depth < MAX_NESTING;

  return (
    <div className="rounded-md border bg-card">
      <div className="flex items-center gap-1 p-1">
        <Button
          variant="ghost"
          size="icon-xs"
          aria-label={open ? "Hide field details" : "Show field details"}
          aria-expanded={open}
          onClick={() => setOpen((current) => !current)}
        >
          {open ? <ChevronDown /> : <ChevronRight />}
        </Button>
        <Input
          aria-label="Field name"
          aria-invalid={problem ? true : undefined}
          className="h-7 min-w-0 flex-1 px-2 font-mono text-xs"
          placeholder="field_name"
          value={field.name}
          onChange={(event) => set({ name: event.target.value.replace(/\s+/g, "_") })}
        />
        <Select
          value={field.type}
          onValueChange={(type) => {
            const next = type as FieldType;
            set({ type: next, children: next === "object" && field.children.length === 0 ? [emptyField()] : field.children });
          }}
        >
          <SelectTrigger size="sm" className="h-7 w-[6.5rem] text-xs" aria-label="Field type">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {FIELD_TYPES.filter((type) => canNest || (type !== "object" && type !== "array")).map((type) => (
              <SelectItem key={type} value={type}>
                {typeLabel(type)}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Button
          variant="ghost"
          size="icon-xs"
          aria-label="Required"
          aria-pressed={field.required}
          title={field.required ? "Required" : "Optional"}
          className={cn(field.required ? "text-brand" : "text-muted-foreground/50")}
          onClick={() => set({ required: !field.required })}
        >
          <Asterisk />
        </Button>
        <Button variant="ghost" size="icon-xs" aria-label="Remove field" onClick={onRemove}>
          <Trash2 />
        </Button>
      </div>

      {isArray && (
        <div className="flex items-center gap-2 px-2 pb-1.5 text-xs text-muted-foreground">
          <span>Items:</span>
          <Select
            value={field.itemType}
            onValueChange={(type) => {
              const next = type as ItemType;
              set({ itemType: next, children: next === "object" && field.children.length === 0 ? [emptyField()] : field.children });
            }}
          >
            <SelectTrigger size="sm" className="h-6 w-[6.5rem] text-xs" aria-label="Item type">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {ITEM_TYPES.filter((type) => canNest || type !== "object").map((type) => (
                <SelectItem key={type} value={type}>
                  {typeLabel(type)}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      )}

      {scalar === "enum" && (
        <div className="px-2 pb-1.5">
          <EnumInput values={field.enumValues} onChange={(enumValues) => set({ enumValues })} />
        </div>
      )}

      {problem && <p className="px-2 pb-1.5 text-xs text-destructive">{problem}</p>}

      {open && (
        <div className="space-y-2 border-t px-2 py-2">
          <Textarea
            aria-label="Field description"
            className="min-h-12 text-xs"
            placeholder="Description: tells the model what this field means"
            value={field.description}
            onChange={(event) => set({ description: event.target.value })}
          />
          <div className="flex flex-wrap items-center gap-3 text-xs">
            {scalar === "string" && (
              <label className="flex items-center gap-1.5">
                Format
                <Select
                  value={field.format || NO_FORMAT}
                  onValueChange={(format) => set({ format: format === NO_FORMAT ? "" : format })}
                >
                  <SelectTrigger size="sm" className="h-6 w-28 text-xs">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value={NO_FORMAT}>any text</SelectItem>
                    {STRING_FORMATS.map((format) => (
                      <SelectItem key={format} value={format}>
                        {format}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </label>
            )}
            <label className="flex items-center gap-1.5">
              <Switch checked={field.nullable} onCheckedChange={(nullable) => set({ nullable })} />
              Can be null
            </label>
            <span className="ml-auto flex gap-0.5">
              <Button variant="ghost" size="icon-xs" aria-label="Move up" disabled={first} onClick={() => onMove(-1)}>
                <ChevronUp />
              </Button>
              <Button variant="ghost" size="icon-xs" aria-label="Move down" disabled={last} onClick={() => onMove(1)}>
                <ChevronDown />
              </Button>
            </span>
          </div>
        </div>
      )}

      {hasChildren && (
        <div className="px-2 pb-2">
          <FieldList
            fields={field.children}
            problems={problems}
            depth={depth + 1}
            onChange={(children) => set({ children })}
          />
        </div>
      )}
    </div>
  );
}

function EnumInput({ values, onChange }: { values: string[]; onChange: (values: string[]) => void }) {
  const [draft, setDraft] = useState("");
  const add = () => {
    const value = draft.trim();
    if (value && !values.includes(value)) onChange([...values, value]);
    setDraft("");
  };
  return (
    <div className="flex flex-wrap items-center gap-1">
      {values.map((value) => (
        <Badge key={value} variant="secondary" className="gap-1 font-mono">
          {value}
          <button type="button" aria-label={`Remove ${value}`} onClick={() => onChange(values.filter((v) => v !== value))}>
            ×
          </button>
        </Badge>
      ))}
      <Input
        aria-label="Add an allowed value"
        className="h-6 w-32 px-2 text-xs"
        placeholder="Add value ↵"
        value={draft}
        onChange={(event) => setDraft(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter" || event.key === ",") {
            event.preventDefault();
            add();
          }
        }}
        onBlur={add}
      />
    </div>
  );
}

// ---------------------------------------------------------------------------
// Templates and saved schemas

const STORAGE_KEY = "docling-serve-ui:saved-schemas";

type SavedSchemas = Record<string, { schemaText: string; instructions: string }>;

function loadSaved(): SavedSchemas {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "{}") as SavedSchemas;
  } catch {
    return {};
  }
}

function storeSaved(saved: SavedSchemas) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(saved));
  } catch {
    // Not persisted; the list lasts for this page load.
  }
}

function SchemaLibrary({ value, onChange }: { value: EditorState; onChange: (value: EditorState) => void }) {
  const [saved, setSaved] = useState<SavedSchemas>(loadSaved);
  const [naming, setNaming] = useState(false);
  const [name, setName] = useState("");

  const update = (next: SavedSchemas) => {
    setSaved(next);
    storeSaved(next);
  };

  const pick = (choice: string) => {
    const [kind, id] = [choice.slice(0, 2), choice.slice(2)];
    if (kind === "t:") {
      const template = SCHEMA_TEMPLATES.find((item) => item.id === id);
      if (template) onChange(editorFromFields(template.build(), value));
    } else if (kind === "s:" && saved[id]) {
      onChange({ ...withSchemaText(value, saved[id].schemaText), instructions: saved[id].instructions });
    } else if (kind === "d:") {
      const { [id]: _removed, ...rest } = saved;
      update(rest);
    }
  };

  if (naming) {
    return (
      <form
        className="flex items-center gap-1"
        onSubmit={(event) => {
          event.preventDefault();
          if (name.trim()) {
            update({ ...saved, [name.trim()]: { schemaText: value.schemaText, instructions: value.instructions } });
          }
          setName("");
          setNaming(false);
        }}
      >
        <Input
          autoFocus
          aria-label="Name of the saved schema"
          className="h-7 w-36 text-xs"
          placeholder="Name"
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
        <Button type="submit" size="xs">
          Save
        </Button>
        <Button type="button" size="xs" variant="ghost" onClick={() => setNaming(false)}>
          Cancel
        </Button>
      </form>
    );
  }

  const names = Object.keys(saved).sort();
  return (
    <div className="flex items-center gap-1">
      <Select value="" onValueChange={pick}>
        <SelectTrigger size="sm" className="h-7 text-xs" aria-label="Start from a template">
          <ListPlus className="size-3.5" />
          <SelectValue placeholder="Templates" />
        </SelectTrigger>
        <SelectContent align="end">
          <SelectGroup>
            <SelectLabel>Templates</SelectLabel>
            {SCHEMA_TEMPLATES.map((template) => (
              <SelectItem key={template.id} value={`t:${template.id}`}>
                {template.label}
              </SelectItem>
            ))}
          </SelectGroup>
          {names.length > 0 && (
            <>
              <SelectSeparator />
              <SelectGroup>
                <SelectLabel>Saved in this browser</SelectLabel>
                {names.map((item) => (
                  <SelectItem key={item} value={`s:${item}`}>
                    {item}
                  </SelectItem>
                ))}
              </SelectGroup>
              <SelectSeparator />
              <SelectGroup>
                <SelectLabel>Delete a saved schema</SelectLabel>
                {names.map((item) => (
                  <SelectItem key={`d-${item}`} value={`d:${item}`} className="text-destructive">
                    <Trash2 className="size-3" /> {item}
                  </SelectItem>
                ))}
              </SelectGroup>
            </>
          )}
        </SelectContent>
      </Select>
      <Button
        variant="ghost"
        size="icon-sm"
        aria-label="Save this schema"
        title="Save this schema in this browser"
        disabled={!value.schemaText.trim()}
        onClick={() => setNaming(true)}
      >
        <Bookmark className="size-3.5" />
      </Button>
    </div>
  );
}
