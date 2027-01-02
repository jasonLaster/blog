import { connect, init, library, push, verify, revision } from "./library.mjs";
import { existsSync, readFileSync, writeFileSync, renameSync } from "node:fs";
import { pathToFileURL } from "node:url";
const file = "data/.sift-revision";
export async function syncLibrary({
  check = false,
  allowRemovals = false,
  auto = false,
} = {}) {
  const rows = library();
  const base = existsSync(file) ? readFileSync(file, "utf8").trim() : "";
  if (auto && base === revision(rows)) return { unchanged: true };
  const db = connect();
  try {
    if (!check && !base) await init(db);
    const result = check ? {} : await push(db, rows, { base, allowRemovals });
    if (check || result.written || result.removed || base !== result.revision)
      result.verified = await verify(db, rows);
    if (!check && base !== result.revision) {
      const tmp = file + "." + process.pid;
      writeFileSync(tmp, result.revision, { mode: 0o600 });
      renameSync(tmp, file);
    }
    return result;
  } finally {
    db.close();
  }
}
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  try {
    console.log(
      await syncLibrary({
        auto: process.argv.includes("--auto"),
        check: process.argv.includes("--check"),
        allowRemovals: process.argv.includes("--allow-removals"),
      }),
    );
  } catch (error) {
    console.error(
      error.code || error.name,
      error.message.split("\n")[0].slice(0, 180),
    );
    process.exitCode = 1;
  }
}
