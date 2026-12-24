#!/usr/bin/env node
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { buildTeam, serializeTeam, parseFrontmatter, CORE_AGENTS } from "./team-json.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const errors = [];
const warnings = [];
const fail = (m) => errors.push(m);
const warn = (m) => warnings.push(m);

const VALID_MODELS = new Set([
  "opus",
  "claude-haiku-4-5-20251001",
]);

const WRITE_ALLOWED = new Set([
  "jazelei",
  "gemini",
  "franco",
  "log",
  "diwa",
  "zelix",
  "noxa-build",
  "noxa-extend",
  "noxa-verify",
  "demo-video",
  "plan",
  "tech-updates",
]);

const STALE_PATTERNS = [/\bopus[\s-]*\d/i, /\bsonnet\b/i];

const EXTERNAL_SKILLS = new Set([
  "frontend-design",
  "code-review",
  "superpowers",
  "loop",
  "simplify",
  "claude-security:claude-security",
  "dataviz",
]);

const read = (p) => readFileSync(join(ROOT, p), "utf8");
const lsMd = (dir) =>
  existsSync(join(ROOT, dir))
    ? readdirSync(join(ROOT, dir)).filter((f) => f.endsWith(".md"))
    : [];

let pluginVersion = null;
try {
  const plugin = JSON.parse(read(".claude-plugin/plugin.json"));
  pluginVersion = plugin.version;
  if (!plugin.name) fail("plugin.json: missing name");
  if (!/^\d+\.\d+\.\d+$/.test(plugin.version || ""))
    fail(`plugin.json: version "${plugin.version}" is not semver (x.y.z)`);
} catch (e) {
  fail(`plugin.json: ${e.message}`);
}
try {
  const market = JSON.parse(read(".claude-plugin/marketplace.json"));
  const entry = (market.plugins || []).find((p) => p.name === "noxadevteam");
  if (!entry) warn("marketplace.json: no plugin entry named 'noxadevteam'");
} catch (e) {
  fail(`marketplace.json: ${e.message}`);
}

const personaFiles = new Set(lsMd("commands/agents").map((f) => f.replace(/\.md$/, "")));
const skillDirs = existsSync(join(ROOT, "skills"))
  ? readdirSync(join(ROOT, "skills"), { withFileTypes: true })
      .filter((d) => d.isDirectory() && existsSync(join(ROOT, "skills", d.name, "SKILL.md")))
      .map((d) => d.name)
  : [];
const skillFiles = new Set([
  ...lsMd("skills").map((f) => f.replace(/\.md$/, "")),
  ...skillDirs,
]);

for (const file of lsMd("commands")) {
  const rel = `commands/${file}`;
  const text = read(rel);
  const slug = file.replace(/\.md$/, "");
  const fm = parseFrontmatter(text);

  if (!fm) {
    fail(`${rel}: missing or malformed frontmatter`);
    continue;
  }
  if (!fm.description) fail(`${rel}: frontmatter missing 'description'`);
  if (!fm["allowed-tools"]) fail(`${rel}: frontmatter missing 'allowed-tools'`);

  if (fm.model && !VALID_MODELS.has(fm.model))
    fail(`${rel}: unknown model "${fm.model}" (allowed: ${[...VALID_MODELS].join(", ")})`);

  const tools = fm["allowed-tools"] || "";
  const unscoped = tools.replace(/\bEdit\(\.noxa\/\*\*\)/g, "");
  if (!WRITE_ALLOWED.has(slug) && /\b(Edit|Write)\b/.test(unscoped))
    fail(`${rel}: read-only command lists Edit/Write in allowed-tools (remove them, or add "${slug}" to WRITE_ALLOWED)`);
}

const scanFiles = [
  ...lsMd("commands").map((f) => `commands/${f}`),
  ...lsMd("commands/agents").map((f) => `commands/agents/${f}`),
  ...lsMd("skills").map((f) => `skills/${f}`),
  ...skillDirs.map((d) => `skills/${d}/SKILL.md`),
];

for (const rel of scanFiles) {
  const text = read(rel);

  for (const m of text.matchAll(/@agents\/([a-z0-9-]+)\.md/g)) {
    if (!personaFiles.has(m[1]))
      fail(`${rel}: @agents/${m[1]}.md references a persona that does not exist`);
  }

  for (const m of text.matchAll(/Skill\("([a-z0-9-]+)"\)/g)) {
    if (!skillFiles.has(m[1]) && !EXTERNAL_SKILLS.has(m[1]))
      fail(`${rel}: Skill("${m[1]}") references a skill with no skills/${m[1]}/SKILL.md`);
  }

  for (const m of text.matchAll(/`([a-z0-9-]+)` [Ss]kill\b/g)) {
    if (!skillFiles.has(m[1]) && !EXTERNAL_SKILLS.has(m[1]))
      fail(`${rel}: \`${m[1]}\` skill has no skills/${m[1]}/SKILL.md (add it to EXTERNAL_SKILLS if it ships elsewhere)`);
  }

  for (const pat of STALE_PATTERNS) {
    if (pat.test(text))
      fail(`${rel}: contains stale model reference matching ${pat} (write "the latest Opus", or use the opus alias)`);
  }
}

const EXPECTED_PERSONAS = CORE_AGENTS;
const agentsMd = existsSync(join(ROOT, "AGENTS.md")) ? read("AGENTS.md") : null;
for (const p of EXPECTED_PERSONAS) {
  if (!personaFiles.has(p)) fail(`commands/agents/${p}.md is missing (expected 9 personas)`);
  const persona = `commands/agents/${p}.md`;
  if (existsSync(join(ROOT, persona)) && !/Cognitive standard/i.test(read(persona)))
    warn(`${persona}: missing the "Cognitive standard" line (persona parity)`);
  if (agentsMd && !agentsMd.includes(`commands/agents/${p}.md`))
    warn(`AGENTS.md: does not reference commands/agents/${p}.md (cross-tool registry out of sync)`);
}

try {
  const plugin = JSON.parse(read(".claude-plugin/plugin.json"));
  if (plugin.hooks) {
    const hooksRel = plugin.hooks.replace(/^\.\//, "");
    if (!existsSync(join(ROOT, hooksRel))) {
      fail(`plugin.json: hooks "${plugin.hooks}" points at a file that does not exist`);
    } else {
      const hooksJson = JSON.parse(read(hooksRel));
      const cmds = [];
      for (const group of Object.values(hooksJson.hooks || {}))
        for (const m of group)
          for (const h of m.hooks || []) if (h.command) cmds.push(h.command);
      for (const cmd of cmds) {
        const m = cmd.match(/hooks\/([A-Za-z0-9._-]+\.c?js)/);
        if (m && !existsSync(join(ROOT, "hooks", m[1])))
          fail(`hooks.json: references hooks/${m[1]} which does not exist`);
      }
    }
  }
} catch (e) {
  fail(`hooks wiring: ${e.message}`);
}

try {
  const expected = serializeTeam(buildTeam(ROOT));
  const current = existsSync(join(ROOT, "team.json")) ? read("team.json") : null;
  if (current !== expected) fail("team.json is out of date: run node scripts/team-json.mjs");
} catch (e) {
  fail(`team.json: ${e.message}`);
}

for (const w of warnings) console.log(`  warn  ${w}`);
if (errors.length === 0) {
  console.log(`\n  OK  noxadevteam v${pluginVersion ?? "?"} — ${scanFiles.length} files validated, 0 errors${warnings.length ? `, ${warnings.length} warning(s)` : ""}`);
  process.exit(0);
}
console.error(`\n  FAIL  ${errors.length} error(s):`);
for (const e of errors) console.error(`   ✗ ${e}`);
process.exit(1);
