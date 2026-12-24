#!/usr/bin/env node
"use strict";

function allow() {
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

if (process.env.NOXA_ALLOW_SECRETS === "1") allow();

const SECRET_PATH = new RegExp(
  [
    "(^|[\\\\/])\\.env(\\.[A-Za-z0-9_-]+)?$",
    "(^|[\\\\/])\\.env\\.[^\\\\/]*",
    "\\.(pem|key|p12|pfx|keystore|jks)$",
    "(^|[\\\\/])id_(rsa|dsa|ecdsa|ed25519)$",
    "(^|[\\\\/])\\.(aws|gcloud|ssh)[\\\\/]",
    "(^|[\\\\/])(credentials|secrets?)(\\.[A-Za-z0-9]+)?$",
    "(^|[\\\\/])\\.npmrc$",
  ].join("|"),
  "i"
);

const SAFE_ENV = /(^|[\\/])\.env\.(example|sample|template|dist)$/i;

function isSecretPath(p) {
  if (!p || typeof p !== "string") return false;
  if (SAFE_ENV.test(p)) return false;
  return SECRET_PATH.test(p);
}

function bashTouchesSecret(cmd) {
  if (!cmd || typeof cmd !== "string") return false;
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
