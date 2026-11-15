#!/usr/bin/env node
// Builds team.json: the team's agents, their skills and the plugin version, for the
// Noxa team dashboard. The output is sorted and has no timestamps, so it is byte-stable
// and the validator can fail when it is out of date.
//
// Zero dependencies. Node >= 18.
//   node scripts/team-json.mjs           write team.json
//   node scripts/team-json.mjs --check   exit 1 if team.json is out of date
import { readFileSync, readdirSync, existsSync, writeFileSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

// The 9 core personas. scripts/validate.mjs checks each one has a persona file.
export const CORE_AGENTS = [
  "android", "bryl", "custodio", "franco", "gab",
  "gemini", "jazelei", "manny", "omhar",
];
const CATALOG_FILE = "zelix-add-skill.md";

// One `key: value` per line between the first two `---`. scripts/validate.mjs uses it too.
export function parseFrontmatter(text) {
  const lines = text.split(/\r?\n/);
  if (lines[0]?.trim() !== "---") return null;
  const end = lines.indexOf("---", 1);
  if (end === -1) return null;
  const fm = {};
  for (const line of lines.slice(1, end)) {
    const i = line.indexOf(":");
    if (i === -1) continue;
    fm[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  return fm;
}

const unquote = (s) => (/^".*"$/.test(s) || /^'.*'$/.test(s) ? s.slice(1, -1) : s);

// The two reference forms the validator resolves: Skill("x") and `x` skill.
function skillMentions(text, known) {
  const found = new Set();
  for (const m of text.matchAll(/Skill\("([a-z0-9-]+)"\)/g)) found.add(m[1]);
  for (const m of text.matchAll(/`([a-z0-9-]+)` [Ss]kill\b/g)) found.add(m[1]);
  return new Set([...found].filter((name) => known.has(name)));
}

// Line 1 is `# <Name> -- <Role>`; `# <Name> <Role>` is accepted for files without the dashes.
function parseHeading(rel, text) {
  const line = text.split(/\r?\n/, 1)[0] ?? "";
  const dashed = line.match(/^# (\S.*?) -- (\S.*)$/);
  if (dashed) return { name: dashed[1].trim(), role: dashed[2].trim() };
  const plain = line.match(/^# (\S+) (\S.*)$/);
  if (plain) return { name: plain[1], role: plain[2].trim() };
  throw new Error(`${rel}: line 1 must be "# <Name> -- <Role>"`);
}

const mdFiles = (dir) =>
  existsSync(dir) ? readdirSync(dir).filter((f) => f.endsWith(".md")).sort() : [];

export function buildTeam(root) {
  const read = (rel) => readFileSync(join(root, rel), "utf8");
  const plugin = JSON.parse(read(".claude-plugin/plugin.json"));

  const skillNames = readdirSync(join(root, "skills"), { withFileTypes: true })
    .filter((d) => d.isDirectory() && existsSync(join(root, "skills", d.name, "SKILL.md")))
    .map((d) => d.name)
    .sort();
  const known = new Set(skillNames);

  const agentFiles = mdFiles(join(root, "commands/agents")).filter((f) => f !== CATALOG_FILE);
  const agents = agentFiles.map((file) => {
    const rel = `commands/agents/${file}`;
    const text = read(rel);
    const id = file.replace(/\.md$/, "");
    return { id, ...parseHeading(rel, text), core: CORE_AGENTS.includes(id), mentions: skillMentions(text, known) };
  });

  // Zelix's catalog lists skills as table rows: | `skill-name` | ...
  const catalogRel = `commands/agents/${CATALOG_FILE}`;
  const catalog = new Set();
  if (existsSync(join(root, catalogRel))) {
    for (const m of read(catalogRel).matchAll(/^\| `([a-z0-9-]+)` \|/gm)) {
      if (known.has(m[1])) catalog.add(m[1]);
    }
  }
  const zelix = agents.find((a) => a.id === "zelix");
  if (zelix) for (const name of catalog) zelix.mentions.add(name);

  let zelixCommand = new Set();
  const commandMentions = new Set();
  for (const file of mdFiles(join(root, "commands"))) {
    const mentions = skillMentions(read(`commands/${file}`), known);
    if (file === "zelix.md") zelixCommand = mentions;
    for (const name of mentions) commandMentions.add(name);
  }

  const everyone = new Set(
    skillNames.filter((name) => agents.length > 0 && agents.every((a) => a.mentions.has(name))),
  );
  const linkedTo = (name, pick) => agents.some((a) => pick(a) && a.mentions.has(name));

  const groupOf = (name) => {
    if (everyone.has(name)) return "everyone";
    if (linkedTo(name, (a) => a.core)) return "agent";
    if (catalog.has(name) || zelixCommand.has(name) || zelix?.mentions.has(name)) return "zelix";
    if (linkedTo(name, () => true)) return "agent";
    if (commandMentions.has(name)) return "pipeline";
    return "unplaced";
  };

  const skills = skillNames.map((name) => {
    const rel = `skills/${name}/SKILL.md`;
    const description = unquote(parseFrontmatter(read(rel))?.description ?? "");
    if (!description) throw new Error(`${rel}: frontmatter has no description`);
    return {
      name,
      description,
      vendored: existsSync(join(root, "skills", name, "NOTICE.md")),
      group: groupOf(name),
    };
  });

  return {
    schemaVersion: 1,
    pluginVersion: plugin.version,
    agents: agents
      .map((a) => ({
        id: a.id,
        name: a.name,
        role: a.role,
        core: a.core,
        skills: [...a.mentions].filter((name) => !everyone.has(name)).sort(),
      }))
      .sort((x, y) => x.id.localeCompare(y.id)),
    skills,
  };
}

export function serializeTeam(team) {
  return `${JSON.stringify(team, null, 2)}\n`;
}

function isMainModule() {
  if (!process.argv[1]) return false;
  try {
    return realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url));
  } catch {
    return false;
  }
}

if (isMainModule()) {
  const root = join(dirname(fileURLToPath(import.meta.url)), "..");
  const target = join(root, "team.json");
  let team;
  let next;
  try {
    team = buildTeam(root);
    next = serializeTeam(team);
  } catch (error) {
    console.error(`team-json: ${error instanceof Error ? error.message : String(error)}`);
    process.exit(1);
  }
  if (process.argv.includes("--check")) {
    const current = existsSync(target) ? readFileSync(target, "utf8") : null;
    if (current !== next) {
      console.error("team.json is out of date: run node scripts/team-json.mjs");
      process.exit(1);
    }
    console.log("team.json is up to date.");
  } else {
    writeFileSync(target, next);
    console.log(`team.json written: ${team.agents.length} agents, ${team.skills.length} skills, v${team.pluginVersion}.`);
  }
}
