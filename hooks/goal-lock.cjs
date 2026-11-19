#!/usr/bin/env node
/**
 * Noxa goal lock: the team's own /goal.
 *
 * Built on the same thing Claude Code's /goal uses: a Stop hook that blocks the
 * turn from ending until a finish line is reached. The finish line is a goal
 * lock file the run writes when the build lock starts:
 *
 *   .noxa/<slug>/goal-lock.json
 *   { "slug": "...", "maxAttempts": 5, "attempts": 0, "state": "running",
 *     "goals": [{ "id": "G1", "text": "...", "status": "not done" }] }
 *
 * Two events, one script:
 *   PostToolUse (Write|Edit|MultiEdit): when a goal-lock.json is written without a
 *     session_id, stamp this session's id, so the lock holds only the session that
 *     made it, never the user's other open sessions.
 *   Stop: for each running lock owned by this session,
 *     - every goal "done" or "waiting on you"  -> state "reached", block once:
 *       "show the user the goal table"
 *     - attempts reached maxAttempts           -> state "stopped", block once:
 *       "stop fixing, report what blocks each goal"
 *     - otherwise                              -> attempts + 1, block: "keep going"
 *   A lock that is "reached" or "stopped" never blocks again.
 *
 * Fail-open: any error, a missing or malformed lock, or NOXA_GOAL_LOCK=off allows
 * the stop. While background agents are still running the stop is allowed too,
 * because their results wake the session again.
 */
"use strict";

const fs = require("fs");
const path = require("path");

const DONE = new Set(["done", "waiting on you"]);
const DEFAULT_MAX = 5;

function allow() {
  process.exit(0);
}

function block(reason) {
  process.stdout.write(JSON.stringify({ decision: "block", reason }));
  process.exit(0);
}

function readJson(file) {
  try {
    return JSON.parse(fs.readFileSync(file, "utf8"));
  } catch {
    return null;
  }
}

function writeJson(file, data) {
  fs.writeFileSync(file, JSON.stringify(data, null, 2) + "\n");
}

function lockFiles(cwd) {
  const root = path.join(cwd, ".noxa");
  let dirs = [];
  try {
    dirs = fs.readdirSync(root, { withFileTypes: true });
  } catch {
    return [];
  }
  return dirs
    .filter((d) => d.isDirectory())
    .map((d) => path.join(root, d.name, "goal-lock.json"))
    .filter((f) => fs.existsSync(f));
}

function isLockPath(p) {
  return typeof p === "string" && /(^|[\\/])\.noxa[\\/][^\\/]+[\\/]goal-lock\.json$/.test(p);
}

function hasBackgroundWork(bg) {
  if (Array.isArray(bg)) return bg.length > 0;
  if (bg && typeof bg === "object") return Object.keys(bg).length > 0;
  return Boolean(bg);
}

function goalLine(g) {
  return g.text ? `${g.id} (${g.text})` : String(g.id);
}

function claim(input) {
  const p = input.tool_input && input.tool_input.file_path;
  if (!isLockPath(p) || !input.session_id) return allow();
  const file = path.isAbsolute(p) ? p : path.join(input.cwd || process.cwd(), p);
  const lock = readJson(file);
  if (!lock || lock.session_id) return allow();
  lock.session_id = input.session_id;
  writeJson(file, lock);
  return allow();
}

function onStop(input) {
  if (hasBackgroundWork(input.background_tasks)) return allow();
  const cwd = input.cwd || process.cwd();
  for (const file of lockFiles(cwd)) {
    const lock = readJson(file);
    if (!lock || lock.session_id !== input.session_id) continue;
    if ((lock.state || "running") !== "running") continue;
    if (!Array.isArray(lock.goals) || lock.goals.length === 0) continue;

    const slug = lock.slug || path.basename(path.dirname(file));
    const rel = path.relative(cwd, file);
    const open = lock.goals.filter((g) => !DONE.has(String(g.status || "").toLowerCase()));
    const max = Number.isInteger(lock.maxAttempts) && lock.maxAttempts > 0 ? lock.maxAttempts : DEFAULT_MAX;
    const attempts = Number.isInteger(lock.attempts) ? lock.attempts : 0;

    if (open.length === 0) {
      lock.state = "reached";
      writeJson(file, lock);
      return block(
        `Goal lock ${slug}: every goal is reached. Now show the user the result: the goal table ` +
          `(each goal done or waiting on you, with one line on what the video or test showed), then ` +
          `the rest of the final report. Do not start new work.`
      );
    }

    if (attempts >= max) {
      lock.state = "stopped";
      writeJson(file, lock);
      return block(
        `Goal lock ${slug}: not reached after ${attempts} extra attempts. Still open: ` +
          `${open.map(goalLine).join("; ")}. Stop fixing now. Show the user the goal table, what ` +
          `was tried for each open goal, what blocks it, and a ready /goal line from the ` +
          `goal-and-loop skill to continue.`
      );
    }

    lock.attempts = attempts + 1;
    writeJson(file, lock);
    return block(
      `Goal lock ${slug}: not reached yet (extra attempt ${lock.attempts} of ${max}). Still open: ` +
        `${open.map(goalLine).join("; ")}. Do not stop and do not ask the user. Fix what blocks ` +
        `these goals (run the verify-and-fix loop on them, or your own fix and check if you are ` +
        `working solo), re-check each goal with evidence, then update the statuses in ${rel}. ` +
        `Show the user the result only when every goal is done.`
    );
  }
  return allow();
}

if (process.env.NOXA_GOAL_LOCK === "off") allow();

let raw = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => (raw += c));
process.stdin.on("end", () => {
  try {
    const input = JSON.parse(raw || "{}");
    if (input.hook_event_name === "PostToolUse") return claim(input);
    if (input.hook_event_name === "Stop") return onStop(input);
    return allow();
  } catch {
    return allow();
  }
});
