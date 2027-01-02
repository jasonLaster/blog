import assert from "node:assert/strict";
import { createClient } from "@libsql/client";
import { writeFileSync, mkdtempSync, mkdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { init, push, verify, library } from "./library.mjs";
const start = process.cwd();
const tmp = mkdtempSync(join(tmpdir(), "sift-"));
const db = createClient({ url: "file::memory:" });
try {
  process.chdir(tmp);
  mkdirSync("data/youtube/playlists", { recursive: true });
  function save(path, x) {
    writeFileSync("data/" + path + ".json", JSON.stringify(x));
  }
  const posts = [
    { id: "1999999999999999999", protected: false, text: "public" },
    { id: "2", protected: true, text: "owner" },
  ];
  save("bookmarks", posts);
  save(
    "ids",
    posts.map((p) => p.id),
  );
  save("labels", { [posts[0].id]: ["alpha"], 2: ["hidden"] });
  save("activity", { likes: posts, reposts: posts.slice(0, 1) });
  save("extra-briefs", {});
  save("youtube/index", {
    playlists: [{ id: "abc", count: 2 }],
    counts: { playlists: 1, expected: 2, total: 2, listsWithGaps: 0 },
  });
  const entries = [1, 2].map((position) => ({
    playlistId: "abc",
    id: "same",
    position,
    status: position === 1 ? "unavailable" : "listed",
  }));
  function videos() {
    save("youtube/playlists/abc", { list: "abc", entries });
  }
  videos();
  await init(db);
  const rows = library();
  assert(!rows.has("labels/2"));
  const first = await push(db, rows);
  assert.equal(first.written, rows.size);
  assert.equal(await verify(db, rows), rows.size);
  assert.equal((await push(db, rows)).written, 0);
  assert.equal(
    (await db.execute("SELECT count(*) n FROM youtube_entries")).rows[0].n,
    2,
  );
  const newPost = { ...posts[0], id: "3" };
  save("activity", { likes: [newPost, ...posts], reposts: posts.slice(0, 1) });
  const added = await push(db, library(), { base: first.revision });
  assert.equal(added.written, 1);
  assert.deepEqual(
    (
      await db.execute(
        "SELECT id FROM x_posts WHERE collection='like' ORDER BY position",
      )
    ).rows.map((r) => r.id),
    ["3", posts[0].id, "2"],
  );
  assert.equal(
    (await db.execute("SELECT position FROM x_posts WHERE id='3'")).rows[0]
      .position,
    1,
  );
  entries[0].title = "changed";
  videos();
  const second = await push(db, library(), { base: added.revision });
  assert.equal(second.written, 1);
  await assert.rejects(
    push(db, rows, { base: first.revision }),
    /Remote library changed/,
  );
  save("labels", {});
  await assert.rejects(
    push(db, library(), { base: second.revision }),
    /Missing/,
  );
  await push(db, library(), { base: second.revision, allowRemovals: true });
  assert.equal(
    (await db.execute("SELECT count(*) n FROM tweet_labels")).rows[0].n,
    0,
  );
  await db.execute("UPDATE sift_items SET body='{}' WHERE kind='like'");
  await assert.rejects(verify(db, library()), /Corrupt/);
  entries.pop();
  videos();
  assert.throws(library);
  console.log(
    "SQLite insert, update, deletion, stale writer, sync integrity and partial capture tests passed",
  );
} finally {
  db.close();
  process.chdir(start);
  rmSync(tmp, { recursive: true, force: true });
}
