#!/usr/bin/env node
/**
 * Noxa privacy guard — a PreToolUse hook.
 *
 * Stops the team (and any subagent it spawns) from reading or editing secret
 * material — .env files, private keys, cloud credentials — during a run. This
 * matters most in the verify-and-fix loop and review commands, which sweep the
 * repo broadly and could otherwise pull secrets into context.
 *
 * Decision model: DENY on a clear secret match, with a reason that explains the
 * escape hatch. To intentionally allow access, re-run with the env var
 * NOXA_ALLOW_SECRETS=1 (the deliberate, logged override).
 *
 * Fail-open: any parse/runtime error allows the tool call. A privacy guard must
 * never wedge the user's whole session.
 *
 * Requires Node (any recent version). Reads the hook payload as JSON on stdin.
 */
"use strict";

function allow() {
  // No output + exit 0 = allow (the default decision).
  process.exit(0);
}

function deny(reason) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: {
        hookEventName: "PreToolUse",
        permissionDecision: "deny",
        permissionDecisionReason: reason,
      },
    })
  );
  process.exit(0);
}

// Explicit, logged override.
if (process.env.NOXA_ALLOW_SECRETS === "1") allow();

// Paths that are secrets. .env.example / .env.sample / .env.template are safe.
const SECRET_PATH = new RegExp(
  [
    "(^|[\\\\/])\\.env(\\.[A-Za-z0-9_-]+)?$", // .env, .env.local, .env.production …
    "(^|[\\\\/])\\.env\\.[^\\\\/]*", // .env.* anywhere in a path segment
    "\\.(pem|key|p12|pfx|keystore|jks)$", // key / cert material
    "(^|[\\\\/])id_(rsa|dsa|ecdsa|ed25519)$", // ssh private keys
    "(^|[\\\\/])\\.(aws|gcloud|ssh)[\\\\/]", // cloud / ssh config dirs
    "(^|[\\\\/])(credentials|secrets?)(\\.[A-Za-z0-9]+)?$", // credentials / secret(s) files
    "(^|[\\\\/])\\.npmrc$", // often holds publish tokens
  ].join("|"),
  "i"
);

// Allowlisted example/sample env files.
const SAFE_ENV = /(^|[\\/])\.env\.(example|sample|template|dist)$/i;

function isSecretPath(p) {
  if (!p || typeof p !== "string") return false;
  if (SAFE_ENV.test(p)) return false;
  return SECRET_PATH.test(p);
}

// For Bash commands: catch reads of secret files via common tools.
function bashTouchesSecret(cmd) {
  if (!cmd || typeof cmd !== "string") return false;
  // tokens that look like secret file paths anywhere in the command
  const tokens = cmd.split(/\s+|["'`=]/).filter(Boolean);
  return tokens.some((t) => isSecretPath(t));
}

let raw = "";
process.stdin.on("data", (c) => (raw += c));
process.stdin.on("end", () => {
  let payload;
  try {
    payload = JSON.parse(raw || "{}");
  } catch {
    return allow();
  }

  const tool = payload.tool_name || payload.toolName || "";
  const input = payload.tool_input || payload.toolInput || {};

  try {
    if (/^(Read|Edit|Write|MultiEdit|NotebookEdit)$/.test(tool)) {
      const p = input.file_path || input.path || input.notebook_path;
      if (isSecretPath(p))
        return deny(
          `Privacy guard: "${p}" looks like secret material (.env / key / credentials). ` +
            `Noxa's Dev Team does not read secrets during a run. If this is intentional, ` +
            `re-run with NOXA_ALLOW_SECRETS=1.`
        );
    } else if (tool === "Grep") {
      const p = input.path || "";
      if (isSecretPath(p))
        return deny(`Privacy guard: refusing to search inside secret path "${p}". Set NOXA_ALLOW_SECRETS=1 to override.`);
    } else if (tool === "Bash") {
      const cmd = input.command || "";
      if (bashTouchesSecret(cmd))
        return deny(
          `Privacy guard: this command references secret material (.env / key / credentials). ` +
            `Noxa's Dev Team does not read secrets during a run. Set NOXA_ALLOW_SECRETS=1 to override.`
        );
    }
  } catch {
    return allow();
  }

  return allow();
});
