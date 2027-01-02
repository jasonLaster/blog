import { collection } from "./scripts/collection.mjs";
import { execFile } from "node:child_process";
import { createServer } from "node:http";
import { readFileSync, existsSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { startPublishing } from "./scripts/publish.mjs";
import { startQueue } from "./scripts/queue.mjs";
process.umask(0o077);
const port = Number(process.env.PORT || 4317);
const posts = collection();
let imported = statSync("data/bookmarks.json").mtime;
const staticFiles = {
  "/": "public/index.html",
  "/app.js": "public/app.js",
  "/style.css": "public/style.css",
  "/icons.js": "node_modules/lucide/dist/umd/lucide.min.js",
  "/inter.woff2":
    "node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
  "/serif.woff2":
    "node_modules/@fontsource-variable/source-serif-4/files/source-serif-4-latin-wght-normal.woff2",
};
const local = (url) => {
  if (!url) return null;
  const key = createHash("sha256").update(url).digest("hex").slice(0, 24);
  // Newly imported media can render before the next static app build.
  if (existsSync("data/media/" + key)) return "/media/" + key;
  return url.startsWith("https://pbs.twimg.com/") ? url : null;
};
function view(p) {
  const { avatar, media, quote, ...other } = p;
  return {
    ...other,
    avatar: local(avatar),
    media: media.map((m) => ({ ...m, url: local(m.url) })).filter((m) => m.url),
    quote: quote && view(quote),
  };
}
let feed, stamp;
function reload() {
  if (existsSync("data/.pending.json")) return;
  const updated = statSync("data/bookmarks.json").mtime;
  const next = [
    updated.getTime(),
    existsSync("data/labels.json") ? statSync("data/labels.json").mtimeMs : 0,
  ].join("/");
  if (stamp === next) return;
  if (stamp) {
    // Retain the queue's array and in-flight post references.
    const current = new Map(posts.map((p) => [p.id, p]));
    const nextPosts = collection().map((p) => {
      if (current.has(p.id)) return current.get(p.id);
      const file = "data/briefs/" + p.id + ".json";
      if (existsSync(file)) p.brief = JSON.parse(readFileSync(file));
      return p;
    });
    posts.splice(0, posts.length, ...nextPosts);
  }
  imported = updated;
  feed = posts.map(view);
  if (existsSync("data/labels.json")) {
    const labels = JSON.parse(readFileSync("data/labels.json"));
    for (const p of feed) if (labels[p.id]) p.labels = labels[p.id];
  }
  stamp = next;
}
reload();
setInterval(() => {
  try {
    reload();
  } catch (e) {
    console.error("Refresh failed", e.name);
  }
}, 3000);
function mirrorLibrary() {
  // Keep uploads outside the HTTP event loop. Never overlap sync jobs.
  execFile(
    process.execPath,
    ["scripts/sync.mjs", "--auto"],
    { timeout: 300000 },
    (error, stdout, stderr) => {
      if (error)
        console.error(new Date(), "SQLite sync failed", stderr.slice(0, 200));
      else if (!stdout.includes("unchanged"))
        console.log(new Date(), "SQLite sync", stdout.trim());
      setTimeout(mirrorLibrary, 60000);
    },
  );
}
let queue;
function readFeed() {
  return {
    imported,
    posts: feed.map((p, i) => ({ ...p, brief: posts[i].brief })),
    status: queue.status(),
    extraBriefs: queue.extras,
  };
}
createServer((req, res) => {
  const host = req.headers.host;
  res.setHeader("Cache-Control", "no-store");
  res.setHeader(
    "Content-Security-Policy",
    "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://pbs.twimg.com",
  );
  res.setHeader("Referrer-Policy", "no-referrer");
  res.setHeader("X-Content-Type-Options", "nosniff");
  function reply(code, data, type = "text/plain") {
    res.writeHead(code, { "Content-Type": type });
    res.end(data);
  }
  const json = (value) => reply(200, JSON.stringify(value), "application/json");
  if (
    !["127.0.0.1:" + port, "localhost:" + port].includes(host) ||
    (req.headers["sec-fetch-site"] === "cross-site" &&
      req.headers["sec-fetch-mode"] !== "navigate")
  )
    return reply(403, "Forbidden");
  const path = req.url.split("?")[0];
  if (req.method === "POST") {
    const m = path.match(/^\/queue\/(pause|resume|next)(?:\/(\d+))?$/);
    if (
      !m ||
      req.headers.origin !== "http://" + host ||
      req.headers["x-sift"] !== "1"
    )
      return reply(403, "Forbidden");
    queue.change(m[1], m[2]);
    return json(queue.status());
  }
  if (path === "/api/activity")
    return reply(
      200,
      existsSync("data/activity.json")
        ? readFileSync("data/activity.json")
        : '{"likes":[],"reposts":[]}',
      "application/json",
    );
  if (path === "/api/worker")
    return json({ sift: true, root: process.cwd(), stamp });
  if (path === "/api/status") return json(queue.status());
  if (path === "/api/feed") return json(readFeed());
  const file = Object.hasOwn(staticFiles, path)
    ? staticFiles[path]
    : /^\/media\/[a-f0-9]{24}$/.test(path)
      ? "data" + path
      : null;
  if (!file || !existsSync(file)) return reply(404, "Not found");
  const buf = readFileSync(file);
  const type =
    {
      html: "text/html; charset=utf-8",
      css: "text/css",
      js: "text/javascript",
      woff2: "font/woff2",
    }[file.split(".").at(-1)] ||
    { 255: "image/jpeg", 137: "image/png", 71: "image/gif", 82: "image/webp" }[
      buf[0]
    ];
  if (type?.startsWith("image/"))
    res.setHeader("Cache-Control", "private, max-age=86400");
  reply(200, buf, type);
}).listen(port, "127.0.0.1", () => {
  queue = startQueue(posts, {
    concurrency: Number(process.env.SIFT_WORKERS ?? 1),
  });
  startPublishing(queue, readFeed, () => stamp).catch((e) =>
    console.error("Sync unavailable", e.message),
  );
  if (existsSync("data/.turso.env")) mirrorLibrary();
  console.log("Sift at http://127.0.0.1:" + port);
});
