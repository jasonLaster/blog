import { publicActivity, publicView } from "./audience.mjs";
import { readFileSync, existsSync, statSync } from "node:fs";
import { parseEnv } from "node:util";
import { ext } from "./image-format.mjs";
import { gzipSync } from "node:zlib";
import { createRequire } from "node:module";
const require = createRequire(
  new URL("../hosted/package.json", import.meta.url),
);
export async function startPublishing(queue, readFeed, revisionOfFeed) {
  if (!existsSync("data/.blob.env")) return;
  const { get, put, list, del } = require("@vercel/blob");
  const token = parseEnv(
    readFileSync("data/.blob.env", "utf8"),
  ).BLOB_READ_WRITE_TOKEN;
  if (!token) throw Error("Missing sync token");
  const options = { token, access: "private", allowOverwrite: true };
  const readerToken = parseEnv(
    readFileSync("data/.reader.env", "utf8"),
  ).BLOB_READ_WRITE_TOKEN;
  if (!readerToken || readerToken === token)
    throw Error("Separate reader credentials required");
  const readerOptions = { ...options, token: readerToken };
  let lastActivity = 0;
  let version = "",
    lastStatus = "",
    lastSync = 0;
  async function sync() {
    try {
      const { blobs } = await list({ token, prefix: "commands/" });
      for (const blob of blobs.sort((a, b) =>
        a.pathname.localeCompare(b.pathname),
      )) {
        const result = await get(blob.pathname, {
          token,
          access: "private",
          useCache: false,
        });
        if (!result) continue;
        const { op } = await new Response(result.stream).json();
        if (/^(pause|resume|next\/\d{15,21})$/.test(op))
          queue.change(...op.split("/"));
        await del(blob.url, { token });
      }
      if (existsSync("data/activity.json")) {
        const changed = statSync("data/activity.json").mtimeMs;
        if (lastActivity !== changed) {
          await put(
            "activity.gz",
            gzipSync(readFileSync("data/activity.json")),
            { ...options, contentType: "application/gzip" },
          );
          const activity = publicActivity(
            JSON.parse(readFileSync("data/activity.json")),
          );
          await put("public/activity.gz", gzipSync(JSON.stringify(activity)), {
            ...readerOptions,
            contentType: "application/gzip",
          });
          lastActivity = changed;
        }
      }
      const state = queue.status(),
        stamp = revisionOfFeed(),
        key = JSON.stringify([state, stamp]);
      if (key !== lastStatus || Date.now() - lastSync > 120000) {
        const snapshot = readFeed();
        for (const p of snapshot.posts)
          if (p.brief) {
            const { searches, ...brief } = p.brief;
            p.brief = brief;
          }
        snapshot.status = { ...state, hosted: true, synced: Date.now() };
        const reader = publicView(snapshot);
        function encode(view) {
          return gzipSync(
            JSON.stringify(view, (key, value) =>
              (key === "avatar" || key === "url") &&
              typeof value === "string" &&
              /^\/media\/[a-f0-9]{24}$/.test(value)
                ? value + ext(value.slice(7))
                : value,
            ),
          );
        }
        const revision = state.ready + ":" + state.extras + ":" + stamp;
        if (version !== revision) {
          await Promise.all([
            put("feed.gz", encode(snapshot), {
              ...options,
              contentType: "application/gzip",
            }),
            put("public/feed.gz", encode(reader), {
              ...readerOptions,
              contentType: "application/gzip",
            }),
          ]);
          version = revision;
        }
        await Promise.all([
          put("status.json", JSON.stringify(snapshot.status), {
            ...options,
            contentType: "application/json",
          }),
          put("public/status.json", JSON.stringify(reader.status), {
            ...readerOptions,
            contentType: "application/json",
          }),
        ]);
        lastStatus = key;
        lastSync = Date.now();
      }
    } catch (e) {
      console.error(new Date(), "Sync failed", e.name, e.message.slice(0, 150));
    } finally {
      setTimeout(sync, queue.status().paused ? 30000 : 15000);
    }
  }
  await sync();
}
