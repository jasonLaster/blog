import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import { visible } from "./audience.mjs";
import { collection } from "./collection.mjs";

// Read the actual signed-out payload. A queue count alone can be ahead of
// publication or hide an old revision with the same number of briefs.
const expected = collection()
  .filter(visible)
  .map(({ id }) => id);
const response = await fetch("https://sift.jlast.io/api/feed");
assert(response.ok, "Public feed is unavailable");
const { posts, status, extraBriefs } = await response.json();
assert(status.public);
assert(!extraBriefs);
assert.deepEqual(
  posts.map(({ id }) => id),
  expected,
);
let ready = 0,
  contexts = 0,
  links = 0;
const missing = [];
for (const post of posts) {
  assert(visible(post), "Nonpublic post in reader");
  const { id, brief } = post;
  if (!brief) {
    missing.push(id);
    continue;
  }
  const { searches, ...saved } = JSON.parse(
    readFileSync("data/briefs/" + id + ".json"),
  );
  assert(searches?.length, "No recorded research on " + id);
  assert.deepEqual(brief, saved, "Stale or unexpected brief for " + id);
  assert(
    brief.title && brief.summary && brief.findings.length,
    "Empty brief for " + id,
  );
  const urls = brief.sources.map((s) => {
    const url = new URL(s.url);
    assert(
      ["http:", "https:"].includes(url.protocol),
      "Invalid source protocol for " + id,
    );
    return url.href;
  });
  assert(new Set(urls).size >= 2, "Missing distinct sources for " + id);
  for (const f of brief.findings) {
    assert(
      f.citations.length &&
        f.citations.every(
          (n) => Number.isInteger(n) && n >= 1 && n <= urls.length,
        ),
      "Invalid citations for " + id,
    );
  }
  links += urls.length;
  ready++;
  if (brief.contextOnly) contexts++;
}
assert.equal(ready, status.ready);
console.log({
  total: posts.length,
  ready,
  contexts,
  links,
  missing: missing.length,
});
if (!process.argv.includes("--progress")) {
  assert.equal(
    missing.length,
    0,
    "Some public bookmarks have no published brief",
  );
}
