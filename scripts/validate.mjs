#!/usr/bin/env node
// Structural validator for the Noxa Dev Team plugin.
//
// Catches the classes of mistake that otherwise ship silently:
//   - a command frontmatter with a missing/unknown model id
//   - a stale model reference (a numbered Opus, which goes out of date on every release)
//   - an @agents/<name>.md link that points at a file that doesn't exist
//   - a Skill("<name>") call, or a prose "the `<name>` skill", with no
//     matching skills/<name>/SKILL.md (checked in commands, personas, and skills)
//   - a read-only review command that can secretly Edit/Write
//   - malformed plugin.json / marketplace.json or a non-semver version
//
// Zero dependencies. Node >= 18. Run: node scripts/validate.mjs
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { buildTeam, serializeTeam, parseFrontmatter, CORE_AGENTS } from "./team-json.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const errors = [];
const warnings = [];
const fail = (m) => errors.push(m);
const warn = (m) => warnings.push(m);

// Model values a command frontmatter is allowed to set. Prefer the `opus` alias:
// it resolves to the newest Opus the running CLI supports, so a command can never
// silently fall back to a stale pinned id on an older CLI. Full ids stay valid for
// explicit pins. Update this list when a new model/alias ships.
const VALID_MODELS = new Set([
  "opus", // alias — always the newest Opus the CLI knows (preferred)
  "claude-haiku-4-5-20251001",
]);

// Commands that legitimately edit the working tree. Everything else under
// commands/ is a read-only reviewer/orchestrator and must NOT list Edit/Write.
const WRITE_ALLOWED = new Set([
  "jazelei",      // builds when asked
  "gemini",       // builds when asked (Mode D)
  "franco",       // debug & fix loop (Mode D)
  "log",          // Diwa writes notes to the Obsidian vault (recall is read-only)
  "diwa",         // Diwa's root /diwa command writes notes to the Obsidian vault
  "zelix",        // Design mode produces builds; routed skills write deliverables
  "noxa-build",
  "noxa-extend",
  "noxa-verify",
  "demo-video",   // writes the demo script and the video run folder (never source code)
  "plan",         // writes brief, plan, plan page and mockup under .noxa/<slug>/ and .gitignore lines (never source code)
  "tech-updates", // drafts skill edits on a new branch from approved dashboard finds (skills/** only)
]);

// Strings that go stale on a model release. The whole team runs on the latest Opus
// through the `opus` alias, so text never names a version. Any Sonnet reference in a live command/skill is a regression to catch.
const STALE_PATTERNS = [/\bopus[\s-]*\d/i, /\bsonnet\b/i];

// Skills that live outside this repo (another plugin, or built into Claude Code).
// A prose reference to one of these resolves even with no skills/<name>/ folder.
// Add a name here only after confirming it really ships elsewhere.
const EXTERNAL_SKILLS = new Set([
  "frontend-design", // frontend-design plugin (claude-plugins-official)
  "code-review",     // built into Claude Code
  "superpowers",     // superpowers plugin
  "loop",            // built into Claude Code (/loop)
  "simplify",        // built into Claude Code (/simplify)
  "claude-security:claude-security", // claude-security plugin (claude-plugins-official)
  "dataviz",         // Claude Code built-in chart skill, used when present
]);

const read = (p) => readFileSync(join(ROOT, p), "utf8");
const lsMd = (dir) =>
  existsSync(join(ROOT, dir))
    ? readdirSync(join(ROOT, dir)).filter((f) => f.endsWith(".md"))
    : [];

// --- 1. manifests ----------------------------------------------------------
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

// --- 2. commands -----------------------------------------------------------
const personaFiles = new Set(lsMd("commands/agents").map((f) => f.replace(/\.md$/, "")));
// Skills live either as flat skills/<name>.md (legacy) or skills/<name>/SKILL.md (current).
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

  // model is optional (pipelines omit it), but if present it must be known
  if (fm.model && !VALID_MODELS.has(fm.model))
    fail(`${rel}: unknown model "${fm.model}" (allowed: ${[...VALID_MODELS].join(", ")})`);

  // read-only commands must not be able to edit files
  const tools = fm["allowed-tools"] || "";
  // A path-scoped Edit(.noxa/**) only lets a reviewer save its report under .noxa/.
  const unscoped = tools.replace(/\bEdit\(\.noxa\/\*\*\)/g, "");
  if (!WRITE_ALLOWED.has(slug) && /\b(Edit|Write)\b/.test(unscoped))
    fail(`${rel}: read-only command lists Edit/Write in allowed-tools (remove them, or add "${slug}" to WRITE_ALLOWED)`);
}

// --- 3. cross-references ----------------------------------------------------
// Collect files with proper paths so @agents refs in subdir files are scanned too.
const scanFiles = [
  ...lsMd("commands").map((f) => `commands/${f}`),
  ...lsMd("commands/agents").map((f) => `commands/agents/${f}`),
  ...lsMd("skills").map((f) => `skills/${f}`),
  ...skillDirs.map((d) => `skills/${d}/SKILL.md`),
];

for (const rel of scanFiles) {
  const text = read(rel);

  // @agents/<name>.md must resolve
  for (const m of text.matchAll(/@agents\/([a-z0-9-]+)\.md/g)) {
    if (!personaFiles.has(m[1]))
      fail(`${rel}: @agents/${m[1]}.md references a persona that does not exist`);
  }

  // Skill("<name>") must resolve
  for (const m of text.matchAll(/Skill\("([a-z0-9-]+)"\)/g)) {
    if (!skillFiles.has(m[1]) && !EXTERNAL_SKILLS.has(m[1]))
      fail(`${rel}: Skill("${m[1]}") references a skill with no skills/${m[1]}/SKILL.md`);
  }

  // prose "the `<name>` skill" must resolve too (this form hid huashu-design)
  for (const m of text.matchAll(/`([a-z0-9-]+)` [Ss]kill\b/g)) {
    if (!skillFiles.has(m[1]) && !EXTERNAL_SKILLS.has(m[1]))
      fail(`${rel}: \`${m[1]}\` skill has no skills/${m[1]}/SKILL.md (add it to EXTERNAL_SKILLS if it ships elsewhere)`);
  }

  // no stale model strings
  for (const pat of STALE_PATTERNS) {
    if (pat.test(text))
      fail(`${rel}: contains stale model reference matching ${pat} (write "the latest Opus", or use the opus alias)`);
  }
}

// --- 4. persona parity ------------------------------------------------------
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

// --- 5. hooks --------------------------------------------------------------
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
      // every referenced hook script under hooks/ must exist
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

// --- 6. team.json freshness ---------------------------------------------
// The Noxa team dashboard reads team.json from main, so it must match the skills and personas.
try {
  const expected = serializeTeam(buildTeam(ROOT));
  const current = existsSync(join(ROOT, "team.json")) ? read("team.json") : null;
  if (current !== expected) fail("team.json is out of date: run node scripts/team-json.mjs");
} catch (e) {
  fail(`team.json: ${e.message}`);
}

// --- report -----------------------------------------------------------------
for (const w of warnings) console.log(`  warn  ${w}`);
if (errors.length === 0) {
  console.log(`\n  OK  noxadevteam v${pluginVersion ?? "?"} — ${scanFiles.length} files validated, 0 errors${warnings.length ? `, ${warnings.length} warning(s)` : ""}`);
  process.exit(0);
}
console.error(`\n  FAIL  ${errors.length} error(s):`);
for (const e of errors) console.error(`   ✗ ${e}`);
process.exit(1);
