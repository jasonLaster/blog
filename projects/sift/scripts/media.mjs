import { readFileSync, existsSync, writeFileSync, renameSync } from "node:fs";
import { createHash } from "node:crypto";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
const posts = JSON.parse(
  readFileSync(process.argv[2] || "data/bookmarks.json"),
);
const paths = new Map();
for (const p of posts.flatMap((post) => [post, post.quote].filter(Boolean))) {
  for (const url of [p.avatar, ...p.media.map((m) => m.url)]) {
    if (!url?.startsWith("https://pbs.twimg.com/")) continue;
    paths.set(url, createHash("sha256").update(url).digest("hex").slice(0, 24));
  }
}
const queue = Array.from(paths);
let failed = 0;
async function worker() {
  while (queue.length) {
    const [url, key] = queue.shift(),
      file = "data/media/" + key;
    if (existsSync(file)) continue;
    for (const link of new Set([
      url.includes("/profile_images/") ? url : url + "?name=small",
      url.replace("_bigger.", "_normal."),
    ])) {
      try {
        const { stdout } = await promisify(execFile)(
          "curl",
          ["-fsS", "--max-time", "18", "--max-filesize", "8000000", link],
          { encoding: "buffer", maxBuffer: 8100000 },
        );
        if (
          !["ffd8ff", "89504e", "474946", "524946"].includes(
            stdout.subarray(0, 3).toString("hex"),
          )
        )
          continue;
        writeFileSync(file + ".tmp", stdout);
        renameSync(file + ".tmp", file);
        break;
      } catch {}
    }
    if (!existsSync(file)) failed++;
  }
}
await Promise.all(Array.from({ length: 6 }, worker));
console.log({ total: paths.size, failed });
