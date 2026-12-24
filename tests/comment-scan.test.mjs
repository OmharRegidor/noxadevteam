import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const SCAN = fileURLToPath(new URL("../skills/no-useless-comments/scripts/scan.py", import.meta.url));

function scan(name, source) {
  const dir = mkdtempSync(join(tmpdir(), "comment-scan-"));
  try {
    const file = join(dir, name);
    writeFileSync(file, source);
    const run = spawnSync("python3", ["-I", SCAN, file], { encoding: "utf8" });
    const lines = run.stdout.split("\n").filter(Boolean).map((l) => Number(l.slice(file.length + 1).split(" ")[0]));
    return { code: run.status, lines };
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

const CLEAN = { code: 0, lines: [] };

test("lists comments with no URL in each kind of file", () => {
  assert.deepEqual(scan("a.ts", "const a = 1; // the count\n/* why */\nlet b;\n"), { code: 1, lines: [1, 2] });
  assert.deepEqual(scan("a.py", "x = 1  # the count\n"), { code: 1, lines: [1] });
  assert.deepEqual(scan("a.yml", "on: push\n# run it\n"), { code: 1, lines: [2] });
  assert.deepEqual(scan("a.css", "a { color: red; } /* brand */\n"), { code: 1, lines: [1] });
  assert.deepEqual(scan("a.md", "# Title\n<!-- note to self -->\n"), { code: 1, lines: [2] });
  assert.deepEqual(scan("a.sql", "select 1; -- one\n"), { code: 1, lines: [1] });
});

test("allows a comment block with an external URL", () => {
  assert.deepEqual(scan("a.ts", "// Safari drops the event\n// https://bugs.webkit.org/show_bug.cgi?id=1\nlet a;\n"), CLEAN);
});

test("a local URL does not count as external", () => {
  assert.equal(scan("a.ts", "// see http://localhost:3000/x\n").code, 1);
  assert.equal(scan("a.ts", "// see http://127.0.0.1/x\n").code, 1);
});

test("allows lines that tools read", () => {
  assert.deepEqual(scan("a.ts", "// eslint-disable-next-line no-console\n// @ts-expect-error\nfoo();\n"), CLEAN);
  assert.deepEqual(scan("a.sh", "#!/bin/sh\necho hi\n"), CLEAN);
  assert.deepEqual(scan("a.py", "import a  # noqa: F401\n"), CLEAN);
});

test("ignores comment signs inside strings, URLs, regexes, JSX text and code fences", () => {
  assert.deepEqual(scan("a.ts", "const u = \"https://a.com/x\"; const s = '// no'; const t = `/* no */`;\n"), CLEAN);
  assert.deepEqual(scan("a.ts", "const r = /[/]\\/\\/x/g;\n"), CLEAN);
  assert.deepEqual(scan("a.tsx", "const a = <p>Don't open http://localhost here</p>;\n"), CLEAN);
  assert.deepEqual(scan("a.py", "x = '# no'\n"), CLEAN);
  assert.deepEqual(scan("a.yml", "color: \"#fff\"\nurl: a#b\n"), CLEAN);
  assert.deepEqual(scan("a.md", "```html\n<!-- example -->\n```\nUse `<!-- x -->`.\n"), CLEAN);
});
