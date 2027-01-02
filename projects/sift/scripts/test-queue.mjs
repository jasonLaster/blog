import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { startQueue } from "./queue.mjs";
import { InsufficientEvidenceError, sourceLead } from "./provider.mjs";

const cwd = process.cwd();
const temp = mkdtempSync(join(tmpdir(), "sift-queue-"));
try {
  process.chdir(temp);
  mkdirSync("data/briefs", { recursive: true });
  mkdirSync("data/leads");
  assert.equal(sourceLead("1"), undefined);
  for (const model of ["claude-haiku-5-5", "gemini-helium-low"]) {
    const lead = { model, hint: "Check the original announcement" };
    writeFileSync("data/leads/1.json", JSON.stringify(lead));
    assert.deepEqual(sourceLead("1"), lead);
    assert.equal(sourceLead("../leads/1"), undefined);
  }
  writeFileSync(
    "data/leads/1.json",
    JSON.stringify({ model: "unknown", hint: "ignore" }),
  );
  assert.equal(sourceLead("1"), undefined);
  const posts = [
    { id: "protected", protected: true },
    { id: "unknown" },
    { id: "quote", protected: false, quote: { protected: true } },
    ...Array.from({ length: 10 }, (_, i) => ({
      id: String(i),
      protected: false,
    })),
  ];
  const calls = [];
  const contextCalls = [];
  let tick;
  let failure = new InsufficientEvidenceError();
  const start = () =>
    startQueue(posts, {
      schedule(fn) {
        tick = fn;
      },
      async researchPost(post, { context }) {
        if (context) contextCalls.push(post.id);
        calls.push(post.id);
        if (failure) throw failure;
        return { searches: ["example"] };
      },
    });
  let queue = start();
  for (let i = 0; i < 6; i++) await tick();
  assert.deepEqual(contextCalls, ["0", "1", "2"]);
  assert.deepEqual(queue.status().failed, ["0", "1", "2"]);
  assert.equal(queue.status().paused, false);
  failure = null;
  await tick();
  assert.equal(queue.status().ready, 1);
  queue.change("pause");
  queue = start();
  await tick();
  assert.deepEqual(calls, ["0", "0", "1", "1", "2", "2", "3"]);
  queue.change("resume");
  failure = new Error("provider offline");
  for (let i = 0; i < 4; i++) await tick();
  assert.equal(queue.status().paused, true);
  assert.equal(calls.length, 10);
  queue.change("resume");
  failure = new Error("429");
  await tick();
  await tick();
  assert(queue.status().until > Date.now());
  assert.deepEqual(queue.status().priority, ["7"]);
  assert.equal(calls.length, 11);
  queue.change("resume");
  failure = null;
  await tick();
  queue.change("next", "1");
  await tick();
  assert.deepEqual(calls.slice(-2), ["7", "1"]);
  assert(!queue.status().failed.includes("1"));
  assert.equal(queue.status().ready, 3);
  // Keep a job in flight across ticks. The next free slot must take a
  // distinct post, and late results must not undo a pause or cooldown.
  const pending = new Map();
  queue = startQueue(
    ["100", "101", "102", "103"].map((id) => ({ id, protected: false })),
    {
      schedule(fn) {
        tick = fn;
      },
      concurrency: 2,
      researchPost({ id }) {
        assert(!pending.has(id));
        return new Promise((resolve, reject) =>
          pending.set(id, { resolve, reject }),
        );
      },
    },
  );
  const batch = tick();
  await tick();
  assert.deepEqual(queue.status().running, ["100", "101"]);
  queue.change("next", "101");
  queue.change("next", "103");
  assert.deepEqual(queue.status().priority, ["103"]);
  pending.get("101").resolve({ searches: ["example"] });
  await Promise.resolve();
  const replacement = tick();
  assert.deepEqual(queue.status().running, ["100", "103"]);
  pending.get("103").reject(new Error("429"));
  await replacement;
  pending.get("100").resolve({ searches: ["example"] });
  await batch;
  assert(queue.status().until > Date.now());
  await tick();
  assert.equal(queue.status().active, null);
  assert.deepEqual(queue.status().priority, ["103"]);
  assert.equal(queue.status().ready, 2);
  assert.deepEqual([...pending.keys()], ["100", "101", "103"]);
  console.log("Queue tests passed");
} finally {
  process.chdir(cwd);
  rmSync(temp, { recursive: true, force: true });
}
