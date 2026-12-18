// Run against file:// so a passing test does not depend on a web server.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
const { chromium } = require("playwright-core");

const url = pathToFileURL(path.resolve(process.argv[2] || "index.html")).href;
const launch = { executablePath: process.env.CHROME_BIN, channel: "chrome" };
const answers = [
  [1, 2],
  [0, 1],
  [2, 1],
  [1, 0],
  [2, 0],
  [1, 2],
];

for (const width of [1366, 390]) {
  test(`offline lessons, navigation and notes at ${width}px`, async (t) => {
    const browser = await chromium.launch(launch);
    t.after(() => browser.close());
    const page = await browser.newPage({ viewport: { width, height: 800 }, reducedMotion: "reduce" });
    page.setDefaultTimeout(3000);
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (request) => {
      if (!request.url().startsWith("file:")) errors.push(request.url());
    });
    const find = (action, i) =>
      page.locator(`button[data-act="${action}"]${i == null ? "" : `[data-i="${i}"]`}`).first();
    const press = (action, i) => find(action, i).click();
    const fits = async () => {
      assert.deepEqual(errors, []);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      assert.deepEqual(
        await page.evaluate(() =>
          Array.from(document.querySelectorAll(".guide,.board,.art,.actions,.choices,.stages"))
            .filter((el) => el.scrollWidth > el.clientWidth + 1)
            .map((el) => el.className),
        ),
        [],
      );
    };
    await page.clock.install();
    await page.goto(url);
    await fits();
    await page.locator(".piece").first().press("Enter");
    assert.match(await page.innerText(".readout"), /4 × 4 = 16/);
    await press("write");
    await page.fill("textarea", "<b>两块长方形</b>");
    await press("save");
    await press("theme");
    await page.reload();
    assert.equal(await page.locator("html").getAttribute("data-theme"), "night");
    await press("notes");
    assert.equal(await page.innerText(".note-row:first-of-type small"), "<b>两块长方形</b>");
    await press("close");
    for (const [i, [first, last]] of answers.entries()) {
      assert.equal(await page.innerText(".meta b"), `LESSON 0${i + 1}`);
      await press("mode", 1);
      await press("expand");
      await page.locator(".knobs input").first().press("End");
      await page.keyboard.press("Escape");
      await page.waitForSelector(".workspace .board");
      await press("reset");
      if (i === 3) {
        await page.locator(".box").nth(0).press("Enter");
        await page.locator(".box").nth(1).press("Enter");
        assert.match(await page.locator(".box").nth(0).getAttribute("aria-label"), /1 个球/);
        assert.match(await page.locator(".box").nth(1).getAttribute("aria-label"), /2 个球/);
      }
      await press("choose", (first + 1) % 3);
      await press("hint");
      await press("hint");
      assert.equal(await page.locator(".hint").count(), 2);
      await fits();
      await press("choose", first);
      assert.ok(await page.isVisible(".feedback.good"));
      await press("stage", 1);
      await press("play");
      await page.clock.fastForward(8000);
      assert.match(await page.innerText(".guide article small"), /第 2 步/);
      await press("play");
      await page.clock.fastForward(8000);
      assert.match(await page.innerText(".guide article small"), /第 2 步/);
      for (let j = 0; j < 4; j++) {
        await press("step", j);
        await page.click("summary");
        assert.ok((await page.innerText("details p")).length > 10);
        await fits();
      }
      await press("stage", 2);
      await fits();
      assert.ok((await page.locator(".argument").count()) >= 3);
      await press("stage", 3);
      await press("choose", (last + 1) % 3);
      assert.ok(await find("finish").isDisabled());
      await press("choose", last);
      await fits();
      await press("finish");
    }
    assert.equal(await page.locator(".complete").count(), 6);
    for (const answer of [0, 2, 1]) {
      await page.locator("#start").press("Home");
      await press("choose", answer);
      await fits();
      await press("next-question");
    }
    assert.match(await page.innerText(".guide"), /挑战完成/);
    await press("science");
    for (let i = 0; i < 6; i++) {
      await press("field", i);
      await fits();
    }
    await page.click("nav [data-act=class]");
    if (width < 980) await press("menu");
    await press("lesson", 2);
    await page.reload();
    assert.equal(await page.innerText(".meta b"), "LESSON 03");
    assert.equal(await page.locator(".complete").count(), 6);
    await fits();
  });
}
