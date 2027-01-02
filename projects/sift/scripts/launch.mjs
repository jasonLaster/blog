import { spawn } from "node:child_process";
import { openSync } from "node:fs";
const log = openSync("data/server.log", "a", 0o600);
const child = spawn(process.execPath, ["server.mjs"], {
  detached: true,
  stdio: ["ignore", log, log],
});
child.unref();
console.log(child.pid);
