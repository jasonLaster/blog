import { chromium } from "playwright";
import assert from "node:assert/strict";
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
  });
  const base = "https://sift.jlast.io";
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(base + "/?view=likes");
  await page.waitForSelector("article", { timeout: 30000 });
  for (const key of ["likes", "reposts", "bookmarks", "sources"]) {
    await page.click("[data-section=" + key + "]");
    await page.waitForSelector("article");
    console.log(key, await page.locator("#count").innerText());
    assert.equal(await page.locator("[data-action]").count(), 0);
    const id = await page.locator("article").first().getAttribute("data-id");
    await page.fill("#query", id);
    assert.equal(
      await page.locator('article[data-id="' + id + '"]').count(),
      1,
    );
    await page.fill("#query", "");
  }
  assert.match(
    await page.locator('a[href*="view=protected"]').getAttribute("href"),
    /^https:\/\/bookmarks-private\.jlast\.io\//,
  );
  await page.click("[data-section=bookmarks]");
  await page.locator("article .original").first().click();
  await page.waitForSelector(".related");
  await page.locator(".related .suggest").first().click();
  assert.equal(await page.locator("h1").innerText(), "Bookmarks");
  for (const width of [1920, 1280, 1070, 930, 390, 320]) {
    await page.setViewportSize({ width, height: 850 });
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    if (width > 800)
      assert.ok(
        await page.evaluate(
          () =>
            document.querySelector("#research").getBoundingClientRect().right >=
            innerWidth - 3,
        ),
      );
  }
  await page.click("#back");
  await page.click("#navButton");
  await page.click("[data-section=reposts]");
  await page.locator("article .by").first().click();
  await page.waitForSelector("#reader");
  assert.deepEqual(errors, []);
  console.log("Signed-out desktop and phone passed");
} finally {
  await browser.close();
}
