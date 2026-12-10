// SPDX-License-Identifier: MIT
import assert from "node:assert/strict";
import { test } from "node:test";
import { strToU8, zipSync } from "fflate";
import { fromZip } from "../src/lib/results.ts";

test("keeps .chunks in source stems while grouping their chunk exports", async () => {
  const content = zipSync({
    "report.chunks.md": strToU8("Document with .chunks in its name"),
    "report.chunks.chunks.jsonl": strToU8('{"text":"chunk"}\n'),
    "report.md": strToU8("Unrelated document"),
  });
  const result = fromZip(
    { content, content_type: "application/zip", filename: null },
    "report.chunks.pdf",
  );

  const filesByDocument = Object.fromEntries(
    result.documents.map((document) => [
      document.filename,
      document.files.map((file) => file.name).sort(),
    ]),
  );
  assert.deepEqual(filesByDocument, {
    "report.chunks": ["report.chunks.chunks.jsonl", "report.chunks.md"],
    report: ["report.md"],
  });
  const markdown = result.documents
    .find((document) => document.filename === "report.chunks")
    ?.files.find((file) => file.format === "md");
  assert.ok(markdown);
  assert.equal(new TextDecoder().decode(await markdown.bytes()), "Document with .chunks in its name");
});

test("still groups ordinary chunk exports with the source document", () => {
  const content = zipSync({
    "notes.md": strToU8("Notes"),
    "notes.chunks.jsonl": strToU8('{"text":"chunk"}\n'),
  });
  const result = fromZip(
    { content, content_type: "application/zip", filename: "notes.zip" },
    "notes.pdf",
  );

  assert.deepEqual(
    result.documents.map((document) => [
      document.filename,
      document.files.map((file) => file.format).sort(),
    ]),
    [["notes", ["chunks", "md"]]],
  );
  assert.equal(result.archive?.name, "notes.zip");
});

test("keeps the source stem in the fallback archive name", () => {
  const result = fromZip(
    {
      content: zipSync({ "report.chunks.md": strToU8("Report") }),
      content_type: "application/zip",
      filename: null,
    },
    "report.chunks.pdf",
  );

  assert.equal(result.archive?.name, "report.chunks.zip");
});
