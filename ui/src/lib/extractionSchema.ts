/**
 * The field builder model and its conversion to and from JSON Schema.
 *
 * The builder covers a common subset of JSON Schema: typed fields, string
 * formats, enums, nested objects, arrays, required fields and descriptions.
 * Annotations (title, examples, default, $comment) are kept as they are.
 * A schema with any other construct ($ref, oneOf, patternProperties, ...)
 * cannot be shown as fields; `fromJsonSchema` then says why.
 */
import type { JsonObject, JsonValue } from "./extract";

export type ScalarType = "string" | "number" | "integer" | "boolean" | "enum";
export type FieldType = ScalarType | "object" | "array";
export type ItemType = ScalarType | "object";

export const FIELD_TYPES: FieldType[] = ["string", "number", "integer", "boolean", "enum", "object", "array"];
export const ITEM_TYPES: ItemType[] = ["string", "number", "integer", "boolean", "enum", "object"];
export const STRING_FORMATS = ["date", "date-time", "time", "email", "uri"] as const;

export interface FieldDef {
  id: string;
  name: string;
  type: FieldType;
  /** For arrays: the type of the items. */
  itemType: ItemType;
  required: boolean;
  nullable: boolean;
  description: string;
  /** For strings (and arrays of strings): a JSON Schema format, or "". */
  format: string;
  /** For enums (and arrays of enums). */
  enumValues: string[];
  /** For objects and arrays of objects: the properties. */
  children: FieldDef[];
  /** Annotations kept as is, so a round trip does not lose them. */
  annotations: JsonObject;
}

let counter = 0;
export function newFieldId(): string {
  counter += 1;
  return `f${counter}`;
}

export function emptyField(overrides: Partial<FieldDef> = {}): FieldDef {
  return {
    id: newFieldId(),
    name: "",
    type: "string",
    itemType: "string",
    required: false,
    nullable: false,
    description: "",
    format: "",
    enumValues: [],
    children: [],
    annotations: {},
    ...overrides,
  };
}

const ANNOTATIONS = ["title", "examples", "default", "$comment"];

// ---------------------------------------------------------------------------
// Fields → JSON Schema

function scalarSchema(type: ScalarType, field: FieldDef): JsonObject {
  if (type === "enum") return { type: "string", enum: field.enumValues };
  const schema: JsonObject = { type };
  if (type === "string" && field.format) schema.format = field.format;
  return schema;
}

function objectSchema(fields: FieldDef[], annotations: JsonObject = {}): JsonObject {
  const properties: JsonObject = {};
  const required: string[] = [];
  for (const field of fields) {
    if (!field.name) continue;
    properties[field.name] = fieldSchema(field);
    if (field.required) required.push(field.name);
  }
  const schema: JsonObject = { ...annotations, type: "object", properties };
  if (required.length > 0) schema.required = required;
  return schema;
}

function withNull(schema: JsonObject, nullable: boolean): JsonObject {
  if (!nullable || typeof schema.type !== "string") return schema;
  const next: JsonObject = { ...schema, type: [schema.type, "null"] };
  if (Array.isArray(schema.enum)) next.enum = [...schema.enum, null];
  return next;
}

function fieldSchema(field: FieldDef): JsonObject {
  let schema: JsonObject;
  if (field.type === "object") {
    schema = objectSchema(field.children);
  } else if (field.type === "array") {
    const items =
      field.itemType === "object" ? objectSchema(field.children) : scalarSchema(field.itemType, field);
    schema = { type: "array", items };
  } else {
    schema = scalarSchema(field.type, field);
  }
  schema = withNull(schema, field.nullable);
  const result: JsonObject = { ...field.annotations, ...schema };
  if (field.description) result.description = field.description;
  return result;
}

export function toJsonSchema(fields: FieldDef[], rootAnnotations: JsonObject = {}): JsonObject {
  return objectSchema(fields, rootAnnotations);
}

// ---------------------------------------------------------------------------
// JSON Schema → fields

export type ParsedSchema =
  | { ok: true; fields: FieldDef[]; rootAnnotations: JsonObject }
  | { ok: false; reason: string };

class Unsupported extends Error {}

function isObject(value: JsonValue | undefined): value is JsonObject {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function pickAnnotations(schema: JsonObject): JsonObject {
  const kept: JsonObject = {};
  for (const key of ANNOTATIONS) if (key in schema) kept[key] = schema[key];
  return kept;
}

function checkKeys(schema: JsonObject, allowed: string[], path: string) {
  for (const key of Object.keys(schema)) {
    if (!allowed.includes(key) && !ANNOTATIONS.includes(key) && key !== "description") {
      throw new Unsupported(`"${key}" at ${path || "the root"}`);
    }
  }
}

/** Splits `["x", "null"]` into the type and a nullable flag. */
function typeOf(schema: JsonObject, path: string): { type: string; nullable: boolean } {
  const raw = schema.type;
  if (typeof raw === "string") return { type: raw, nullable: false };
  if (Array.isArray(raw)) {
    const others = raw.filter((t) => t !== "null");
    if (others.length === 1 && typeof others[0] === "string" && raw.length === 2) {
      return { type: others[0], nullable: true };
    }
  }
  throw new Unsupported(`the type at ${path || "the root"} (use one type, or one type and "null")`);
}

function parseScalar(schema: JsonObject, type: string, path: string): Partial<FieldDef> & { type: ScalarType } {
  if (Array.isArray(schema.enum)) {
    if (type !== "string") throw new Unsupported(`a non-string enum at ${path}`);
    checkKeys(schema, ["type", "enum"], path);
    return { type: "enum", enumValues: schema.enum.filter((v): v is string => typeof v === "string") };
  }
  if (type === "string") {
    checkKeys(schema, ["type", "format"], path);
    if (schema.format !== undefined && typeof schema.format !== "string") throw new Unsupported(`"format" at ${path}`);
    return { type: "string", format: (schema.format as string | undefined) ?? "" };
  }
  if (type === "number" || type === "integer" || type === "boolean") {
    checkKeys(schema, ["type"], path);
    return { type };
  }
  throw new Unsupported(`the type "${type}" at ${path}`);
}

function parseProperties(schema: JsonObject, path: string): FieldDef[] {
  checkKeys(schema, ["type", "properties", "required"], path);
  const properties = schema.properties ?? {};
  if (!isObject(properties)) throw new Unsupported(`"properties" at ${path || "the root"}`);
  const required = Array.isArray(schema.required) ? schema.required : [];
  return Object.entries(properties).map(([name, value]) => {
    if (!isObject(value)) throw new Unsupported(`the property "${name}"`);
    const field = parseField(value, path ? `${path}.${name}` : name);
    return { ...field, name, required: required.includes(name) };
  });
}

const KNOWN_KEYS = ["type", "properties", "required", "items", "enum", "format"];

function parseField(schema: JsonObject, path: string): FieldDef {
  // Name an unknown keyword ($ref, anyOf, ...) before the type check fails on it.
  checkKeys(schema, KNOWN_KEYS, path);
  const { type, nullable } = typeOf(schema, path);
  const base = emptyField({
    nullable,
    description: typeof schema.description === "string" ? schema.description : "",
    annotations: pickAnnotations(schema),
  });
  if (type === "object") {
    return { ...base, type: "object", children: parseProperties(schema, path) };
  }
  if (type === "array") {
    checkKeys(schema, ["type", "items"], path);
    const items = schema.items;
    if (!isObject(items)) throw new Unsupported(`an array without one "items" schema at ${path}`);
    const itemPath = `${path}[]`;
    const { type: itemType, nullable: itemNullable } = typeOf(items, itemPath);
    if (itemNullable) throw new Unsupported(`nullable items at ${itemPath}`);
    if (Object.keys(pickAnnotations(items)).length > 0 || typeof items.description === "string") {
      throw new Unsupported(`annotations on the items at ${itemPath}`);
    }
    if (itemType === "object") {
      return { ...base, type: "array", itemType: "object", children: parseProperties(items, itemPath) };
    }
    const scalar = parseScalar(items, itemType, itemPath);
    return { ...base, ...scalar, type: "array", itemType: scalar.type };
  }
  return { ...base, ...parseScalar(schema, type, path) };
}

export function fromJsonSchema(schema: JsonValue): ParsedSchema {
  try {
    if (!isObject(schema)) throw new Unsupported("a schema that is not an object");
    checkKeys(schema, KNOWN_KEYS, "");
    const { type, nullable } = typeOf(schema, "");
    if (type !== "object" || nullable) throw new Unsupported('a root that is not "type": "object"');
    return { ok: true, fields: parseProperties(schema, ""), rootAnnotations: pickAnnotations(schema) };
  } catch (error) {
    if (error instanceof Unsupported) return { ok: false, reason: error.message };
    throw error;
  }
}

// ---------------------------------------------------------------------------
// Checks

export interface FieldProblem {
  id: string;
  message: string;
}

/** Problems that make the builder output unusable: empty or duplicate names, empty enums. */
export function fieldProblems(fields: FieldDef[]): FieldProblem[] {
  const problems: FieldProblem[] = [];
  const visit = (list: FieldDef[]) => {
    const seen = new Set<string>();
    for (const field of list) {
      if (!field.name.trim()) problems.push({ id: field.id, message: "The field needs a name." });
      else if (seen.has(field.name)) problems.push({ id: field.id, message: `"${field.name}" is used twice.` });
      seen.add(field.name);
      const isEnum = field.type === "enum" || (field.type === "array" && field.itemType === "enum");
      if (isEnum && field.enumValues.length === 0) {
        problems.push({ id: field.id, message: "Add at least one allowed value." });
      }
      const hasChildren = field.type === "object" || (field.type === "array" && field.itemType === "object");
      if (hasChildren) {
        if (field.children.length === 0) problems.push({ id: field.id, message: "Add at least one sub-field." });
        visit(field.children);
      }
    }
  };
  visit(fields);
  return problems;
}

export interface SchemaShape {
  /** Bytes of the compact JSON, as the server counts them (non-ASCII escaped). */
  size: number;
  keys: number;
  depth: number;
}

/** Mirrors `_check_definition_size` and `_json_shape` in docling_serve/policy.py. */
export function measure(value: JsonValue): SchemaShape {
  // Python's json.dumps escapes non-ASCII characters as \uXXXX (6 bytes each).
  const text = JSON.stringify(value).replace(/[^\x00-\x7f]/g, "\\uXXXX");
  let depth = 0;
  let keys = 0;
  const stack: [JsonValue, number][] = [[value, 1]];
  while (stack.length > 0) {
    const [node, level] = stack.pop()!;
    if (Array.isArray(node)) {
      depth = Math.max(depth, level);
      for (const child of node) stack.push([child, level + 1]);
    } else if (node !== null && typeof node === "object") {
      depth = Math.max(depth, level);
      const entries = Object.values(node);
      keys += entries.length;
      for (const child of entries) stack.push([child, level + 1]);
    }
  }
  return { size: text.length, keys, depth };
}

export interface ShapeLimits {
  max_schema_size: number;
  max_schema_keys: number;
  max_schema_depth: number;
}

/** Messages for each limit that the value goes over. */
export function shapeViolations(shape: SchemaShape, limits: ShapeLimits | undefined, label: string): string[] {
  if (!limits) return [];
  const messages: string[] = [];
  if (shape.size > limits.max_schema_size) {
    messages.push(`The ${label} is ${shape.size} bytes. The server maximum is ${limits.max_schema_size}.`);
  }
  if (shape.keys > limits.max_schema_keys) {
    messages.push(`The ${label} has ${shape.keys} object keys. The server maximum is ${limits.max_schema_keys}.`);
  }
  if (shape.depth > limits.max_schema_depth) {
    messages.push(`The ${label} is nested ${shape.depth} levels deep. The server maximum is ${limits.max_schema_depth}.`);
  }
  return messages;
}

// ---------------------------------------------------------------------------
// Starter templates

const f = (name: string, type: FieldType, extra: Partial<FieldDef> = {}) => emptyField({ name, type, ...extra });

export interface SchemaTemplate {
  id: string;
  label: string;
  build: () => FieldDef[];
}

export const SCHEMA_TEMPLATES: SchemaTemplate[] = [
  {
    id: "invoice",
    label: "Invoice",
    build: () => [
      f("invoice_number", "string", { required: true }),
      f("issue_date", "string", { format: "date" }),
      f("vendor", "string", { required: true }),
      f("currency", "string", { description: "ISO 4217 code, for example EUR" }),
      f("total", "number", { required: true }),
      f("line_items", "array", {
        itemType: "object",
        children: [f("description", "string"), f("quantity", "number"), f("amount", "number")],
      }),
    ],
  },
  {
    id: "paper",
    label: "Scientific paper",
    build: () => [
      f("title", "string", { required: true }),
      f("authors", "array", {
        itemType: "object",
        children: [f("name", "string", { required: true }), f("affiliation", "string")],
      }),
      f("publication_year", "integer"),
      f("keywords", "array", { itemType: "string" }),
      f("abstract", "string"),
    ],
  },
  {
    id: "receipt",
    label: "Receipt",
    build: () => [
      f("merchant", "string", { required: true }),
      f("date", "string", { format: "date" }),
      f("payment_method", "enum", { enumValues: ["cash", "card", "other"] }),
      f("total", "number", { required: true }),
    ],
  },
  {
    id: "contract",
    label: "Contract",
    build: () => [
      f("parties", "array", { itemType: "string", required: true }),
      f("effective_date", "string", { format: "date" }),
      f("termination_date", "string", { format: "date" }),
      f("governing_law", "string"),
      f("auto_renewal", "boolean"),
    ],
  },
];
