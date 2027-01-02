import { connect, init, library, push, verify, revision } from "./library.mjs";
import { existsSync, readFileSync, writeFileSync, renameSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { updateLabels } from "./labels.mjs";
import { withWriter } from "./writer.mjs";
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
    if (
      !check &&
      (!base ||
        !String(
          (
            await db.execute(
              "SELECT sql FROM sqlite_master WHERE type='view' AND name='x_posts'",
            )
          ).rows[0]?.sql,
        ).includes("row_number()"))
    )
      await init(db);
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
      await withWriter(() => {
        if (process.argv.includes("--auto")) updateLabels();
        return syncLibrary({
          auto: process.argv.includes("--auto"),
          check: process.argv.includes("--check"),
          allowRemovals: process.argv.includes("--allow-removals"),
        });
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
