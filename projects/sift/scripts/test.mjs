import { chromium } from "playwright";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const page = await browser.newPage({
    viewport: { width: 1366, height: 900 },
  });
  let errors = [];
  page.on("pageerror", (e) => {
    console.error(e);
    errors.push(e);
  });
  page.on("console", (msg) => {
    if (["error", "warning"].includes(msg.type()))
      console.log(msg.text().slice(0, 200));
  });
  await page.goto("http://127.0.0.1:4317");
  await page.waitForSelector("article", { timeout: 5000 });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(450);
  await page.screenshot({ path: "data/desktop.png" });
  const ids = JSON.parse(readFileSync("data/ids.json"));
  let data = await (
    await page.request.get("http://127.0.0.1:4317/api/feed")
  ).json();
  assert.deepEqual(
    data.posts.map((p) => p.id),
    ids,
  );
  assert.equal(new Set(ids).size, ids.length);
  assert.equal(
    await page.locator("#count").innerText(),
    ids.length.toLocaleString(),
  );
  await page.locator(".preview").first().click();
  await page.keyboard.press("Escape");
  const selected = data.posts.find((p, i) => i > 0 && p.brief?.title);
  assert(selected);
  await page.locator('article[data-id="' + selected.id + '"] .by').click();
  assert.equal(await page.locator("h2").innerText(), selected.brief.title);
  await page.locator("#query").fill("rentosertib");
  assert.ok((await page.locator("article").count()) >= 1);
  await page.locator("#query").fill("noresultsxyz321");
  await page.locator("#clear").click();
  await page.locator("#sort").click();
  await page.locator("#orders button").nth(1).click();
  assert.equal(
    await page.locator("article").first().getAttribute("data-id"),
    ids.at(-1),
  );
  await page.locator("#filter").click();
  await page.locator("#filters button").nth(1).click();
  assert.equal(
    await page.locator("#count").innerText(),
    data.posts.filter((p) => p.brief).length.toLocaleString(),
  );
  await page.reload();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForSelector("article");
  await page.waitForTimeout(350);
  await page.screenshot({ path: "data/mobile.png" });
  await page.locator('article[data-id="' + selected.id + '"] .by').click();
  await page.waitForSelector(".finding");
  await page.screenshot({ path: "data/reading.png" });
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await page.locator("#back").click();
  await page.locator("#progress").click();
  await page.waitForSelector("#queue");
  assert.equal(errors.length, 0);
  console.log("Passed", ids.length, "bookmarks");
} finally {
  await browser.close();
}
