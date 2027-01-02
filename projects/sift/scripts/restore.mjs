import { connect, download, revision, library } from "./library.mjs";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import assert from "node:assert/strict";
process.umask(0o077);
const db = connect();
try {
  const rows = await download(db);
  mkdirSync("data", { recursive: true });
  const target = mkdtempSync(resolve("data/restore-"));
  process.chdir(target);
  mkdirSync("data/briefs", { recursive: true });
  mkdirSync("data/youtube/playlists", { recursive: true });
  const select = (kind) =>
    [...rows.values()]
      .filter((r) => r.kind === kind)
      .sort((a, b) => a.position - b.position);
  const write = (name, data) =>
    writeFileSync("data/" + name + ".json", JSON.stringify(data), {
      flag: "wx",
    });
  const values = (kind) => select(kind).map((r) => JSON.parse(r.body));
  const keyed = (kind) =>
    Object.fromEntries(select(kind).map((r) => [r.id, JSON.parse(r.body)]));
  const posts = values("bookmark");
  write("bookmarks", posts);
  write(
    "ids",
    posts.map((p) => p.id),
  );
  write("activity", { likes: values("like"), reposts: values("repost") });
  for (const [id, b] of Object.entries(keyed("brief"))) {
    assert(/^\d+$/.test(id));
    write("briefs/" + id, b);
  }
  write("extra-briefs", keyed("extra"));
  write("labels", keyed("labels"));
  const playlists = values("playlist");
  const entries = values("video");
  const membership = new Map();
  for (const list of playlists) {
    assert(/^[\w-]+$/.test(list.id));
    const items = entries.filter((v) => v.playlistId === list.id);
    write("youtube/playlists/" + list.id, {
      list: list.id,
      total: items.length,
      entries: items,
    });
    for (const v of items)
      if (v.id) {
        if (!membership.has(v.id)) membership.set(v.id, []);
        membership
          .get(v.id)
          .push({ playlistId: list.id, position: v.position });
      }
  }
  write("youtube/membership", Object.fromEntries(membership));
  write("youtube/index", {
    source: "https://www.youtube.com/feed/playlists",
    counts: {
      playlists: playlists.length,
      total: entries.length,
      expected: entries.length,
      uniqueIds: membership.size,
      listsWithGaps: 0,
    },
    playlists,
  });
  assert.equal(revision(library()), revision(rows));
  writeFileSync("data/.sift-revision", revision(rows));
  console.log("Verified restored records", rows.size, "in", target);
} finally {
  db.close();
}
