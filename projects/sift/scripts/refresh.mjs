import assert from "node:assert/strict";
import {
  existsSync,
  readFileSync,
  writeFileSync,
  renameSync,
  statSync,
} from "node:fs";
import { pathToFileURL } from "node:url";
import { execFileSync } from "node:child_process";
import { syncLibrary } from "./sync.mjs";
import { library } from "./library.mjs";
import { install, withWriter } from "./writer.mjs";
import { labelsFor } from "./labels.mjs";
process.umask(0o077);
const read = (path) => JSON.parse(readFileSync(path + ".json", "utf8"));
const write = (path, data) => {
  const tmp = path + ".tmp-" + process.pid;
  writeFileSync(tmp, JSON.stringify(data));
  renameSync(tmp, path + ".json");
};
function config() {
  const account = readFileSync("data/.x-account", "utf8").trim();
  assert(/^[A-Za-z0-9_]{1,15}$/.test(account));
  const { likes, reposts } = read("data/activity");
  const head = (rows) => rows.slice(0, 80).map((p) => p.id);
  const last = existsSync("data/last-youtube.json")
    ? read("data/last-youtube")
    : 0;
  return {
    account,
    bookmarks: head(read("data/bookmarks")),
    likes: head(likes),
    reposts: head(reposts),
    youtubeDue: Date.now() - last > 23 * 3600000,
  };
}

function validate(post) {
  assert(typeof post.id === "string" && /^\d{1,21}$/.test(post.id));
  assert(
    typeof post.protected === "boolean" &&
      typeof post.handle === "string" &&
      /^\w{1,15}$/.test(post.handle),
  );
  assert(typeof post.text === "string" && Array.isArray(post.media));
  for (const url of [post.avatar, ...post.media.map((m) => m.url)].filter(
    Boolean,
  ))
    assert(typeof url === "string" && url.startsWith("https://pbs.twimg.com/"));
  if (post.quote) validate(post.quote);
}
export function merge(old, head) {
  const known = new Set(old.map((p) => p.id));
  const anchors = new Set(old.slice(0, 80).map((p) => p.id));
  const ids = new Set();
  let matches = 0;
  for (const p of head) {
    validate(p);
    assert(!ids.has(p.id), "Duplicate in capture");
    ids.add(p.id);
    if (anchors.has(p.id)) matches++;
  }
  assert(matches >= 4, "Incomplete timeline");
  const fresh = head.filter((p) => !known.has(p.id));
  return [...fresh, ...old];
}

export function youtubeChanges(dir) {
  const prev = read("data/youtube/index");
  const next = read(dir + "/index");
  const { playlists, counts } = next;
  assert(
    playlists.length === counts.playlists &&
      counts.listsWithGaps === 0 &&
      counts.total === counts.expected,
  );
  const byId = new Map(playlists.map((p) => [p.id, p]));
  assert(byId.size === playlists.length);
  for (const p of prev.playlists) {
    const current = byId.get(p.id);
    assert(current && current.count >= p.count, "Missing playlist or entries");
    if (p.kind === "created" && p.ownerUrl)
      assert(current.ownerUrl === p.ownerUrl, "Different YouTube account");
  }
  const changed = new Map();
  let total = 0;
  for (const p of playlists) {
    assert(/^[\w-]+$/.test(p.id) && p.file === "playlists/" + p.id + ".json");
    const name = "playlists/" + p.id;
    const list = read(dir + "/" + name);
    assert(list.list === p.id && list.entries.length === p.count);
    const remaining = new Map();
    for (const [i, e] of list.entries.entries()) {
      assert(
        e.position === i + 1 &&
          e.playlistId === p.id &&
          /^[\w-]{11}$/.test(e.id),
      );
      remaining.set(e.id, (remaining.get(e.id) || 0) + 1);
      total++;
    }
    const path = "data/youtube/" + name;
    const prior = existsSync(path + ".json") ? read(path).entries : [];
    for (const entry of prior) {
      assert(
        remaining.get(entry.id) > 0,
        "Video removed or capture incomplete",
      );
      remaining.set(entry.id, remaining.get(entry.id) - 1);
    }
    if (JSON.stringify(prior) !== JSON.stringify(list.entries))
      changed.set(path + ".json", list);
  }
  assert(total === counts.total);
  if (changed.size || JSON.stringify(prev) !== JSON.stringify(next)) {
    for (const file of [
      "membership",
      "coverage",
      "library",
      "recheck",
      "filters",
      "owned",
      "index",
    ])
      changed.set("data/youtube/" + file + ".json", read(dir + "/" + file));
  }
  return changed;
}

export function prepare(run, sources) {
  const files = new Map(),
    result = {};
  const bookmarks = read("data/bookmarks");
  const activity = read("data/activity");
  let posts = bookmarks;
  for (const source of sources) {
    try {
      if (/^run-\d+$/.test(source)) {
        const changes = youtubeChanges("data/youtube/" + source);
        for (const [path, data] of changes) files.set(path, data);
        files.set("data/last-youtube.json", Date.now());
        result.youtube = changes.size ? "updated" : "unchanged";
        continue;
      }
      assert(["bookmarks", "likes", "reposts"].includes(source));
      const old = source === "bookmarks" ? bookmarks : activity[source];
      const next = merge(old, read(run + "/" + source));
      result[source] = next.length - old.length;
      if (!result[source]) continue;
      if (source === "bookmarks") {
        posts = next;
        files.set(
          "data/ids.json",
          posts.map((p) => p.id),
        );
        files.set("data/bookmarks.json", posts);
      } else {
        activity[source] = next;
        files.set("data/activity.json", activity);
      }
    } catch {
      result[source.startsWith("run-") ? "youtube" : source] =
        "held for review";
    }
  }
  const labels = labelsFor(posts);
  if (JSON.stringify(labels) !== JSON.stringify(read("data/labels")))
    files.set("data/labels.json", labels);
  return { files, result };
}
async function ensureWorker() {
  const url = "http://127.0.0.1:4317/api/worker";
  const status = async () => fetch(url, { signal: AbortSignal.timeout(4000) });
  let res;
  try {
    res = await status();
  } catch (e) {
    if (e.cause?.code !== "ECONNREFUSED") throw e;
    execFileSync(process.execPath, ["scripts/launch.mjs"]);
    for (let i = 0; i < 15 && !res; i++) {
      await new Promise((r) => setTimeout(r, 400));
      res = await status().catch(() => null);
    }
  }
  assert(
    res?.ok && (await res.json()).root === process.cwd(),
    "Check Sift worker checkout",
  );
}
async function apply(run, sources) {
  await ensureWorker();
  assert(/^data\/pull-\d+$/.test(run) && statSync(run).isDirectory());
  assert(sources.every((s) => /^(bookmarks|likes|reposts|run-\d+)$/.test(s)));
  return withWriter(async () => {
    library();
    const { files, result } = prepare(run, sources);
    install(files);
    write(run + "/result", result);
    const sync = await syncLibrary({ auto: true });
    return { ...result, sync };
  });
}
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  const [, , op, run, ...sources] = process.argv;
  if (op === "config") console.log(JSON.stringify(config()));
  else if (op === "apply")
    console.log(JSON.stringify(await apply(run, sources)));
  else throw Error("Expected config or apply");
}
