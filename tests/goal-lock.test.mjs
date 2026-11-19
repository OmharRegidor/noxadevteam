import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HOOK = join(dirname(fileURLToPath(import.meta.url)), "..", "hooks", "goal-lock.cjs");

function run(input, env = {}) {
  const r = spawnSync("node", [HOOK], {
    input: JSON.stringify(input),
    encoding: "utf8",
    env: { ...process.env, NOXA_GOAL_LOCK: "", ...env },
  });
  assert.equal(r.status, 0);
  return r.stdout ? JSON.parse(r.stdout) : null;
}

function project(lock) {
  const cwd = mkdtempSync(join(tmpdir(), "goal-lock-"));
  mkdirSync(join(cwd, ".noxa", "demo"), { recursive: true });
  const file = join(cwd, ".noxa", "demo", "goal-lock.json");
  if (lock) writeFileSync(file, JSON.stringify(lock));
  return { cwd, file, read: () => JSON.parse(readFileSync(file, "utf8")) };
}

const stop = (cwd, extra = {}) => ({ hook_event_name: "Stop", session_id: "s1", cwd, ...extra });
const goals = (...statuses) => statuses.map((status, i) => ({ id: `G${i + 1}`, text: `goal ${i + 1}`, status }));

test("no lock: stop is allowed", () => {
  const { cwd } = project(null);
  assert.equal(run(stop(cwd)), null);
});

test("open goal: blocks, counts the attempt, names the goal", () => {
  const p = project({ session_id: "s1", state: "running", attempts: 0, maxAttempts: 3, goals: goals("done", "not done") });
  const out = run(stop(p.cwd));
  assert.equal(out.decision, "block");
  assert.match(out.reason, /G2 \(goal 2\)/);
  assert.match(out.reason, /attempt 1 of 3/);
  assert.equal(p.read().attempts, 1);
});

test("all goals done or waiting on you: blocks once to show the result, then allows", () => {
  const p = project({ session_id: "s1", state: "running", goals: goals("done", "waiting on you") });
  const out = run(stop(p.cwd));
  assert.equal(out.decision, "block");
  assert.match(out.reason, /every goal is reached/);
  assert.equal(p.read().state, "reached");
  assert.equal(run(stop(p.cwd)), null);
});

test("attempts used up: blocks once to report, then allows", () => {
  const p = project({ session_id: "s1", state: "running", attempts: 2, maxAttempts: 2, goals: goals("not done") });
  const out = run(stop(p.cwd));
  assert.match(out.reason, /not reached after 2 extra attempts/);
  assert.equal(p.read().state, "stopped");
  assert.equal(run(stop(p.cwd)), null);
});

test("lock of another session never blocks", () => {
  const p = project({ session_id: "other", state: "running", goals: goals("not done") });
  assert.equal(run(stop(p.cwd)), null);
});

test("unclaimed lock never blocks", () => {
  const p = project({ state: "running", goals: goals("not done") });
  assert.equal(run(stop(p.cwd)), null);
});

test("background agents still running: allows without counting", () => {
  const p = project({ session_id: "s1", state: "running", attempts: 0, goals: goals("not done") });
  assert.equal(run(stop(p.cwd, { background_tasks: [{ id: "a" }] })), null);
  assert.equal(p.read().attempts, 0);
});

test("NOXA_GOAL_LOCK=off allows", () => {
  const p = project({ session_id: "s1", state: "running", goals: goals("not done") });
  assert.equal(run(stop(p.cwd), { NOXA_GOAL_LOCK: "off" }), null);
});

test("malformed lock and bad input fail open", () => {
  const { cwd, file } = project(null);
  writeFileSync(file, "{not json");
  assert.equal(run(stop(cwd)), null);
  const r = spawnSync("node", [HOOK], { input: "garbage", encoding: "utf8" });
  assert.equal(r.status, 0);
  assert.equal(r.stdout, "");
});

test("PostToolUse stamps the writing session onto an unclaimed lock only", () => {
  const p = project({ state: "running", goals: goals("not done") });
  run({ hook_event_name: "PostToolUse", session_id: "s1", cwd: p.cwd, tool_input: { file_path: p.file } });
  assert.equal(p.read().session_id, "s1");
  run({ hook_event_name: "PostToolUse", session_id: "s2", cwd: p.cwd, tool_input: { file_path: p.file } });
  assert.equal(p.read().session_id, "s1");
});

test("PostToolUse ignores other files", () => {
  const p = project({ state: "running", goals: goals("not done") });
  run({ hook_event_name: "PostToolUse", session_id: "s1", cwd: p.cwd, tool_input: { file_path: join(p.cwd, "x.json") } });
  assert.equal(p.read().session_id, undefined);
});
