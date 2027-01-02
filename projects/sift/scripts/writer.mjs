// One lock across manual imports, scheduled pulls, and the minute mirror.
// SQLite releases it even if the process is killed during a network request.
import { DatabaseSync } from "node:sqlite";
import {
  existsSync,
  readFileSync,
  renameSync,
  rmSync,
  writeFileSync,
} from "node:fs";
const journal = "data/.pending.json";
function finish() {
  if (!existsSync(journal)) return;
  for (const path of JSON.parse(readFileSync(journal))) {
    if (existsSync(path + ".next")) renameSync(path + ".next", path);
  }
  rmSync(journal);
}
export async function withWriter(job) {
  const lock = new DatabaseSync("data/writer.sqlite");
  try {
    lock.exec("PRAGMA busy_timeout=60000; BEGIN IMMEDIATE");
    finish();
    return await job();
  } finally {
    lock.close();
  }
}
export function install(files) {
  for (const [path, value] of files)
    writeFileSync(path + ".next", JSON.stringify(value), { mode: 0o600 });
  writeFileSync(journal + ".tmp", JSON.stringify([...files.keys()]), {
    mode: 0o600,
  });
  renameSync(journal + ".tmp", journal);
  finish();
}
