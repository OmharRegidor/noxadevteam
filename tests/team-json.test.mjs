// Unit tests for scripts/team-json.mjs. Node built-in runner, no install:
//   node --test "tests/*.test.mjs"
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { buildTeam, serializeTeam } from "../scripts/team-json.mjs";

const REPO = join(dirname(fileURLToPath(import.meta.url)), "..");

function fixture(files) {
  const root = mkdtempSync(join(tmpdir(), "team-json-"));
  for (const [rel, text] of Object.entries(files)) {
    mkdirSync(dirname(join(root, rel)), { recursive: true });
    writeFileSync(join(root, rel), text);
  }
  return root;
}

const skill = (description) => `---\nname: x\ndescription: ${description}\n---\n# Body\n`;

const base = () => ({
  ".claude-plugin/plugin.json": JSON.stringify({ name: "p", version: "9.8.7" }),
  "skills/shared/SKILL.md": skill("Used by every agent"),
  "skills/front/SKILL.md": skill('"Quoted description"'),
  "skills/vend/SKILL.md": skill("Vendored skill"),
  "skills/vend/NOTICE.md": "MIT",
  "skills/catalog-only/SKILL.md": skill("In the catalog"),
  "skills/pipe/SKILL.md": skill("Only a command uses it"),
  "skills/lonely/SKILL.md": skill("Nobody uses it"),
  "skills/no-skill-file/README.md": "not a skill",
  "commands/agents/jazelei.md":
    '# Jazelei -- Senior Frontend Engineer\nUse Skill("front") and the `shared` skill. Skill("unknown-skill").\n',
  "commands/agents/franco.md": "# Franco -- Senior QA Engineer\nAlways use Skill(\"shared\") and the `vend` skill.\n",
  "commands/agents/zelix.md": '# Zelix -- Skill Catalog\nUse Skill("shared").\n',
  "commands/agents/zelix-add-skill.md": "| skill | what |\n|---|---|\n| `catalog-only` | x |\n| `not-real` | y |\n",
  "commands/noxa-build.md": 'Run Skill("pipe").\n',
});

test("buildTeam reads version, agents and skills from the tree", (t) => {
  const root = fixture(base());
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const team = buildTeam(root);
  assert.equal(team.schemaVersion, 1);
  assert.equal(team.pluginVersion, "9.8.7");
  assert.deepEqual(
    team.agents.map((a) => a.id),
    ["franco", "jazelei", "zelix"],
    "the catalog file is not an agent; agents are sorted by id",
  );
  assert.deepEqual(
    team.skills.map((s) => s.name),
    ["catalog-only", "front", "lonely", "pipe", "shared", "vend"],
    "only folders with a SKILL.md count, sorted",
  );
});

test("buildTeam reads name and role from the heading and marks core agents", (t) => {
  const root = fixture(base());
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const byId = Object.fromEntries(buildTeam(root).agents.map((a) => [a.id, a]));
  assert.deepEqual(
    { name: byId.jazelei.name, role: byId.jazelei.role, core: byId.jazelei.core },
    { name: "Jazelei", role: "Senior Frontend Engineer", core: true },
  );
  assert.equal(byId.zelix.core, false);
});

test("buildTeam groups skills: everyone, agent, zelix, pipeline, unplaced", (t) => {
  const root = fixture(base());
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const group = Object.fromEntries(buildTeam(root).skills.map((s) => [s.name, s.group]));
  assert.deepEqual(group, {
    shared: "everyone",
    front: "agent",
    vend: "agent",
    "catalog-only": "zelix",
    pipe: "pipeline",
    lonely: "unplaced",
  });
});

test("buildTeam leaves skills used by everyone and unknown names out of agent lists", (t) => {
  const root = fixture(base());
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const byId = Object.fromEntries(buildTeam(root).agents.map((a) => [a.id, a]));
  assert.deepEqual(byId.jazelei.skills, ["front"]);
  assert.deepEqual(byId.franco.skills, ["vend"]);
  assert.deepEqual(byId.zelix.skills, ["catalog-only"], "catalog rows count for Zelix; unknown rows are dropped");
});

test("buildTeam marks vendored skills and unquotes descriptions", (t) => {
  const root = fixture(base());
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const byName = Object.fromEntries(buildTeam(root).skills.map((s) => [s.name, s]));
  assert.equal(byName.vend.vendored, true);
  assert.equal(byName.front.vendored, false);
  assert.equal(byName.front.description, "Quoted description");
});

test("buildTeam accepts a heading without the -- separator", (t) => {
  const root = fixture({ ...base(), "commands/agents/gab.md": "# Gab Senior DevOps Engineer\n" });
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const gab = buildTeam(root).agents.find((a) => a.id === "gab");
  assert.deepEqual({ name: gab.name, role: gab.role }, { name: "Gab", role: "Senior DevOps Engineer" });
});

test("buildTeam fails on an agent file with no heading", (t) => {
  const root = fixture({ ...base(), "commands/agents/manny.md": "no heading here\n" });
  t.after(() => rmSync(root, { recursive: true, force: true }));
  assert.throws(() => buildTeam(root), /commands\/agents\/manny\.md: line 1/);
});

test("buildTeam fails on a skill with no description", (t) => {
  const root = fixture({ ...base(), "skills/empty/SKILL.md": "---\nname: empty\n---\n" });
  t.after(() => rmSync(root, { recursive: true, force: true }));
  assert.throws(() => buildTeam(root), /skills\/empty\/SKILL\.md: frontmatter has no description/);
});

test("buildTeam fails on a skill with no frontmatter", (t) => {
  const root = fixture({ ...base(), "skills/bare/SKILL.md": "# Just a body\n" });
  t.after(() => rmSync(root, { recursive: true, force: true }));
  assert.throws(() => buildTeam(root), /no description/);
});

test("buildTeam with no agents puts no skill in everyone", (t) => {
  const files = base();
  for (const k of Object.keys(files)) if (k.startsWith("commands/")) delete files[k];
  const root = fixture(files);
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const team = buildTeam(root);
  assert.deepEqual(team.agents, []);
  assert.ok(team.skills.every((s) => s.group === "unplaced"));
});

test("serializeTeam is byte-stable and ends with one newline", (t) => {
  const root = fixture(base());
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const a = serializeTeam(buildTeam(root));
  const b = serializeTeam(buildTeam(root));
  assert.equal(a, b);
  assert.ok(a.endsWith("}\n") && !a.endsWith("\n\n"));
  assert.deepEqual(JSON.parse(a), buildTeam(root));
  assert.doesNotMatch(a, /"(builtAt|generatedAt|timestamp)"/);
});

test("on this repo: team.json is current, with 9 core agents and a description for every skill", () => {
  const team = buildTeam(REPO);
  assert.equal(readFileSync(join(REPO, "team.json"), "utf8"), serializeTeam(team));
  assert.equal(team.agents.filter((a) => a.core).length, 9);
  assert.ok(team.skills.length > 0 && team.skills.every((s) => s.description.length > 0));
  const plugin = JSON.parse(readFileSync(join(REPO, ".claude-plugin/plugin.json"), "utf8"));
  assert.equal(team.pluginVersion, plugin.version);
});
