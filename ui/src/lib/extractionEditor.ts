/**
 * State of the extraction spec editor, and the spec it sends.
 *
 * `schemaText` is the source of truth for the JSON Schema. The Fields view
 * writes it on each change. The JSON view parses it into fields when the
 * builder can show the schema. The editor is independent of the Extract tab,
 * so the Convert tab can use it when convert takes extraction options.
 */
import type { ExtractionInputCapabilities } from "./capabilities";
import type { ExtractionSpec, JsonObject, JsonValue } from "./extract";
import {
  type FieldDef,
  fieldProblems,
  fromJsonSchema,
  measure,
  shapeViolations,
  toJsonSchema,
} from "./extractionSchema";

export type EditorView = "fields" | "json";

export interface EditorState {
  view: EditorView;
  fields: FieldDef[];
  rootAnnotations: JsonObject;
  schemaText: string;
  /** Why the Fields view cannot show the schema, or null. */
  fieldsBlocked: string | null;
  templateEnabled: boolean;
  templateText: string;
  instructions: string;
}

export function schemaTextOf(fields: FieldDef[], rootAnnotations: JsonObject = {}): string {
  return fields.length === 0 ? "" : JSON.stringify(toJsonSchema(fields, rootAnnotations), null, 2);
}

export function editorFromFields(fields: FieldDef[], base?: EditorState): EditorState {
  return {
    view: base?.view ?? "fields",
    fields,
    rootAnnotations: {},
    schemaText: schemaTextOf(fields),
    fieldsBlocked: null,
    templateEnabled: base?.templateEnabled ?? false,
    templateText: base?.templateText ?? "",
    instructions: base?.instructions ?? "",
  };
}

export function emptyEditor(): EditorState {
  return editorFromFields([]);
}

/** The editor after a change in the Fields view. */
export function withFields(state: EditorState, fields: FieldDef[]): EditorState {
  return { ...state, fields, schemaText: schemaTextOf(fields, state.rootAnnotations), fieldsBlocked: null };
}

/** The editor after a change of the JSON Schema text. */
export function withSchemaText(state: EditorState, schemaText: string): EditorState {
  if (schemaText.trim() === "") {
    return { ...state, schemaText, fields: [], rootAnnotations: {}, fieldsBlocked: null };
  }
  let parsed: JsonValue;
  try {
    parsed = JSON.parse(schemaText) as JsonValue;
  } catch {
    // Keep the fields of the last valid text; the error shows under the editor.
    return { ...state, schemaText };
  }
  const result = fromJsonSchema(parsed);
  if (!result.ok) {
    return { ...state, schemaText, fieldsBlocked: `The field view cannot show ${result.reason}.` };
  }
  return {
    ...state,
    schemaText,
    fields: result.fields,
    rootAnnotations: result.rootAnnotations,
    fieldsBlocked: null,
  };
}

export interface SpecResult {
  spec: ExtractionSpec | null;
  /** Problems that block the request. */
  errors: string[];
}

function parseObject(text: string, label: string, errors: string[]): JsonObject | null {
  if (text.trim() === "") return null;
  try {
    const value = JSON.parse(text) as JsonValue;
    if (value === null || typeof value !== "object" || Array.isArray(value)) {
      errors.push(`The ${label} must be a JSON object.`);
      return null;
    }
    return value;
  } catch (error) {
    errors.push(`The ${label} is not valid JSON: ${error instanceof Error ? error.message : String(error)}`);
    return null;
  }
}

/**
 * The spec to send, and the problems that the server would reject. The limits
 * are the server's own, from `/v1/capabilities`; without them only the shape
 * of the spec is checked.
 */
export function specFromEditor(state: EditorState, limits?: ExtractionInputCapabilities): SpecResult {
  const errors: string[] = [];
  if (state.view === "fields") {
    for (const problem of fieldProblems(state.fields)) errors.push(problem.message);
  }
  const jsonSchema = parseObject(state.schemaText, "JSON Schema", errors);
  const templateAllowed = limits?.allow_native_template ?? false;
  const nativeTemplate =
    state.templateEnabled && templateAllowed ? parseObject(state.templateText, "native template", errors) : null;
  if (!jsonSchema && !nativeTemplate && errors.length === 0) {
    errors.push(templateAllowed ? "Add a field, a JSON Schema or a native template." : "Add at least one field.");
  }
  if (jsonSchema) errors.push(...shapeViolations(measure(jsonSchema), limits, "JSON Schema"));
  if (nativeTemplate) errors.push(...shapeViolations(measure(nativeTemplate), limits, "native template"));

  const instructionsAllowed = limits?.allow_instructions ?? true;
  const instructions = instructionsAllowed ? state.instructions.trim() : "";
  if (limits && instructions.length > limits.max_instructions_length) {
    errors.push(
      `The instructions have ${instructions.length} characters. The server maximum is ${limits.max_instructions_length}.`,
    );
  }

  if (errors.length > 0) return { spec: null, errors };
  const spec: ExtractionSpec = {};
  if (jsonSchema) spec.json_schema = jsonSchema;
  if (nativeTemplate) spec.native_template = nativeTemplate;
  if (instructions) spec.instructions = instructions;
  return { spec, errors };
}
