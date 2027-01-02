import { createClient } from "@libsql/client";
import { createHash, randomUUID } from "node:crypto";
import { readFileSync, existsSync } from "node:fs";
import { parseEnv } from "node:util";
import assert from "node:assert/strict";
import { collection } from "./collection.mjs";
import { visible } from "./audience.mjs";

export function connect() {
  const env = existsSync("data/.turso.env")
    ? parseEnv(readFileSync("data/.turso.env", "utf8"))
    : process.env;
  assert(
    env.TURSO_AUTH_TOKEN && /^libsql:\/\//.test(env.TURSO_DATABASE_URL),
    "Set private Turso credentials",
  );
  return createClient({
    url: env.TURSO_DATABASE_URL,
    authToken: env.TURSO_AUTH_TOKEN,
  });
}
const hash = (text) => createHash("sha256").update(text).digest("hex");
const json = (file) =>
  JSON.parse(readFileSync("data/" + file + ".json", "utf8"));

export function library() {
  const rows = new Map();
  const add = (kind, id, position, value) => {
    const key = kind + "/" + id;
    assert(!rows.has(key), "Duplicate library key in " + kind);
    const body = JSON.stringify(value);
    rows.set(key, {
      kind,
      id,
      position,
      body,
      digest: hash(JSON.stringify([position, body])),
    });
  };
  const posts = collection();
  assert.deepEqual(
    posts.map((p) => p.id),
    json("ids"),
    "Incomplete bookmark capture",
  );
  const activity = json("activity");
  for (const [kind, list] of Object.entries({
    bookmark: posts,
    like: activity.likes,
    repost: activity.reposts,
  })) {
    assert(list.length > 0, "Empty " + kind + " import");
    list.forEach((post, i) => {
      assert(typeof post.id === "string" && /^\d+$/.test(post.id));
      // Anchor X order to the oldest end so prepending one post changes one row.
      add(kind, post.id, i - list.length, post);
      if (kind === "bookmark" && existsSync("data/briefs/" + post.id + ".json"))
        add("brief", post.id, 0, json("briefs/" + post.id));
    });
  }
  for (const [id, brief] of Object.entries(json("extra-briefs")))
    add("extra", id, 0, brief);
  if (existsSync("data/labels.json")) {
    const labels = json("labels");
    for (const post of posts.filter(visible)) {
      const tags = labels[post.id];
      if (!tags) continue;
      assert(
        Array.isArray(tags) &&
          tags.every((t) => typeof t === "string" && t.trim()),
        "Invalid labels",
      );
      add("labels", post.id, 0, [...new Set(tags)]);
    }
  }
  const index = json("youtube/index");
  assert(
    index.counts.playlists > 0 &&
      index.counts.listsWithGaps === 0 &&
      index.counts.expected === index.counts.total,
    "Incomplete YouTube export",
  );
  assert.equal(index.playlists.length, index.counts.playlists);
  let positions = 0;
  index.playlists.forEach((card, i) => {
    assert(/^[\w-]+$/.test(card.id));
    const list = json("youtube/playlists/" + card.id);
    assert.equal(list.list, card.id);
    assert.equal(list.entries.length, card.count);
    add("playlist", card.id, i + 1, card);
    list.entries.forEach((entry, j) => {
      assert.equal(entry.playlistId, card.id);
      assert.equal(entry.position, j + 1);
      add("video", card.id + "/" + entry.position, entry.position, entry);
      positions++;
    });
  });
  assert.equal(positions, index.counts.total);
  return rows;
}

export function revision(rows) {
  return hash(
    JSON.stringify(
      [...rows]
        .map(([key, r]) => [key, r.digest])
        .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)),
    ),
  );
}
export async function init(db) {
  await db.batch(
    [
      "CREATE TABLE IF NOT EXISTS sift_items(kind TEXT, id TEXT, position INTEGER NOT NULL, body TEXT NOT NULL CHECK(json_valid(body)), digest TEXT NOT NULL, PRIMARY KEY(kind,id)) WITHOUT ROWID",
      "CREATE TABLE IF NOT EXISTS sift_state(singleton INTEGER PRIMARY KEY CHECK(singleton=1), revision TEXT NOT NULL, synced TEXT NOT NULL)",
      "CREATE TABLE IF NOT EXISTS sift_delta(run TEXT, kind TEXT, id TEXT, position INTEGER, body TEXT, digest TEXT, created INTEGER DEFAULT(unixepoch()), PRIMARY KEY(run,kind,id)) WITHOUT ROWID",
      "CREATE TABLE IF NOT EXISTS sift_guard(ok INTEGER NOT NULL CHECK(ok=1))",
      "DROP VIEW IF EXISTS x_posts",
      `CREATE VIEW IF NOT EXISTS x_posts AS SELECT kind AS collection,id,row_number() OVER (PARTITION BY kind ORDER BY position) AS position,json_extract(body,'$.handle') AS handle,json_extract(body,'$.text') AS text,json_extract(body,'$.quote.id') AS quote_id,body FROM sift_items WHERE kind IN ('bookmark','like','repost')`,
      `CREATE VIEW IF NOT EXISTS research AS SELECT id,kind,json_extract(body,'$.title') AS title,json_extract(body,'$.topic') AS topic,body FROM sift_items WHERE kind IN ('brief','extra')`,
      `CREATE VIEW IF NOT EXISTS youtube_entries AS SELECT json_extract(body,'$.playlistId') AS playlist_id,position,json_extract(body,'$.id') AS video_id,json_extract(body,'$.title') AS title,json_extract(body,'$.channel') AS channel,json_extract(body,'$.status') AS status,body FROM sift_items WHERE kind='video'`,
      `CREATE VIEW IF NOT EXISTS tweet_labels AS SELECT s.id AS post_id,j.value AS label FROM sift_items s,json_each(s.body) j WHERE s.kind='labels'`,
    ],
    "write",
  );
}
async function head(db) {
  return (
    (await db.execute("SELECT revision FROM sift_state")).rows[0]?.revision ??
    ""
  );
}
// A single Mac owns writes. Upload changes in bounded requests. Readers see
// either the old library or the entire new one, including reordered playlists.
export async function push(db, rows, { allowRemovals = false, base } = {}) {
  const before = await head(db);
  const next = revision(rows);
  if (before === next) return { revision: next, written: 0, removed: 0 };
  assert(
    !before || before === base,
    "Remote library changed. Verify the local export before syncing.",
  );
  const old = new Map(
    (await db.execute("SELECT kind,id,digest FROM sift_items")).rows.map(
      (r) => [r.kind + "/" + r.id, r],
    ),
  );
  const changes = [];
  for (const [key, r] of rows) {
    if (old.get(key)?.digest !== r.digest) changes.push(r);
    old.delete(key);
  }
  assert(
    allowRemovals || !old.size,
    "Missing " +
      old.size +
      " existing rows. Check the export before using --allow-removals.",
  );
  const written = changes.length;
  for (const { kind, id } of old.values()) changes.push({ kind, id });
  const run = randomUUID();
  try {
    await db.execute(
      "DELETE FROM sift_delta WHERE created < unixepoch()-86400",
    );
    for (let i = 0; i < changes.length;) {
      const chunk = [];
      let size = 0;
      while (i < changes.length && size < 300000) {
        const r = changes[i++];
        chunk.push(r);
        size += Buffer.byteLength(JSON.stringify(r));
      }
      await db.execute({
        sql: `INSERT INTO sift_delta(run,kind,id,position,body,digest)
        SELECT ?,value->>'kind',value->>'id',value->>'position',value->>'body',value->>'digest' FROM json_each(?)`,
        args: [run, JSON.stringify(chunk)],
      });
    }
    await db.batch(
      [
        {
          sql: "INSERT INTO sift_guard SELECT COALESCE((SELECT revision FROM sift_state),'')=? AND (SELECT count(*) FROM sift_delta WHERE run=?)=?",
          args: [before, run, changes.length],
        },
        "DELETE FROM sift_guard",
        {
          sql: "DELETE FROM sift_items WHERE (kind,id) IN (SELECT kind,id FROM sift_delta WHERE run=? AND body IS NULL)",
          args: [run],
        },
        {
          sql: "INSERT OR REPLACE INTO sift_items SELECT kind,id,position,body,digest FROM sift_delta WHERE run=? AND body IS NOT NULL",
          args: [run],
        },
        {
          sql: "INSERT OR REPLACE INTO sift_state VALUES (1,?,datetime('now'))",
          args: [next],
        },
        { sql: "DELETE FROM sift_delta WHERE run=?", args: [run] },
      ],
      "write",
    );
  } catch (e) {
    await db
      .execute({ sql: "DELETE FROM sift_delta WHERE run=?", args: [run] })
      .catch(() => {});
    throw e;
  }
  return { revision: next, written, removed: old.size };
}

export async function verify(db, rows) {
  const remote = await download(db);
  assert.equal(
    revision(rows),
    revision(remote),
    "Database differs from local library",
  );
  return remote.size;
}

// Read a consistent revision, rejecting partial or concurrent pulls.
export async function download(db) {
  const start = await head(db);
  assert(start, "Empty database");
  const result = new Map();
  for (let offset = 0; ; offset += 300) {
    const { rows } = await db.execute({
      sql: "SELECT * FROM sift_items ORDER BY kind,id LIMIT 300 OFFSET ?",
      args: [offset],
    });
    for (const row of rows) {
      assert.equal(
        hash(JSON.stringify([row.position, row.body])),
        row.digest,
        "Corrupt library row",
      );
      result.set(row.kind + "/" + row.id, row);
    }
    if (rows.length < 300) break;
  }
  assert(
    revision(result) === start && (await head(db)) === start,
    "Remote changed during download",
  );
  return result;
}
