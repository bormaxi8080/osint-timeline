import { chromium, webkit } from "playwright";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, resolve } from "node:path";

const server = createServer(async (req, res) => {
  let path = new URL(req.url, "http://localhost").pathname;
  if (!path.startsWith("/osint-timeline/")) return res.writeHead(404).end();
  let file = resolve(
    "_site",
    path.slice("/osint-timeline/".length) +
      (path.endsWith("/") ? "index.html" : ""),
  );
  try {
    const bytes = await readFile(file);
    res.setHeader(
      "Content-Type",
      {
        ".html": "text/html; charset=utf-8",
        ".css": "text/css",
        ".js": "text/javascript",
        ".json": "application/json",
        ".svg": "image/svg+xml",
        ".wasm": "application/wasm",
        ".webp": "image/webp",
        ".png": "image/png",
      }[extname(file)] || "application/octet-stream",
    );
    res.end(bytes);
  } catch {
    res.writeHead(404).end();
  }
});
await new Promise((done) => server.listen(0, "127.0.0.1", done));
const base = "http://127.0.0.1:" + server.address().port + "/osint-timeline/";
try {
  for (let engine of [chromium, webkit]) {
    const browser = await engine.launch(
      engine === chromium && process.env.CHROME
        ? { executablePath: process.env.CHROME }
        : {},
    );
    try {
      const p = await browser.newPage({
        viewport: { width: engine === webkit ? 390 : 1320, height: 870 },
      });
      p.setDefaultTimeout(12000);
      const failures = [];
      p.on("pageerror", (err) => failures.push(String(err)));
      p.on("response", (r) => {
        if (r.status() >= 400) failures.push(r.url());
      });
      async function go(path) {
        await p.goto(base + path);
        assert(
          await p.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth + 1,
          ),
          "overflow " + path,
        );
      }
      const issues = JSON.parse(await readFile("_site/issues.json"));
      const latest = issues[0];
      await go("");
      assert.equal(
        await p.locator(".latest").getAttribute("href"),
        "/osint-timeline/issues/" + latest.id + "/",
      );
      if (process.env.PREVIEW)
        await p.screenshot({ path: "../" + engine.name() + ".png" });
      await p.click("#theme");
      await go("archive/?view=calendar&year=" + latest.date.slice(0, 4));
      assert(await p.locator("html.light").count());
      assert.equal(await p.locator(".month:visible").count(), 12);
      assert.equal(await p.locator(".days a").count(), issues.length);
      await p.click("[data-view=gallery]");
      await p.selectOption("#year", "2023");
      assert.equal(
        await p.locator(".card:visible").count(),
        issues.filter((i) => i.date.startsWith("2023")).length,
      );
      await go("issues/1/");
      await p.click("article .bar .save");
      await p.click("article .actions .save");
      await p.click("#focus");
      assert(await p.locator("body.focus").count());
      await go("issues/" + latest.id + "/");
      assert(await p.locator(".cover").evaluate((el) => el.naturalWidth > 0));
      await go("search/?q=Magika");
      await p.waitForSelector("#results a");
      await p.waitForSelector("#fulltext summary");
      assert((await p.locator("#results").innerText()).includes("#105"));
      await p.click("#fulltext summary");
      assert(
        (
          await p.locator("#fulltext a").first().getAttribute("href")
        ).startsWith("/osint-timeline/"),
      );
      await go("resources/?q=github.com/google/magika");
      await p.click("#results h3 a");
      await p.waitForSelector("article h2");
      assert((await p.locator("article").innerText()).includes("#47"));
      await go("issues/47/");
      assert(
        (
          await p.locator("article .bar a").nth(1).getAttribute("href")
        ).startsWith("https://osintech.substack.com/p/"),
      );
      await go("health/");
      assert((await p.locator(".box").count()) >= 3);
      await go("collections/");
      assert.equal(await p.locator(".grid a").count(), 11);
      await go("collections/telegram/");
      await p.fill("#table-filter", "TGStat");
      assert(await p.locator("tbody tr:visible").count());
      await go("search/?q=type:tool+year:2025+domain:github.com");
      await p.waitForSelector("#results a");
      assert(
        (await p.locator("#results small").first().innerText()).includes(
          "2025",
        ),
      );
      await p.click("#save-query");
      await go("saved/");
      assert.equal(await p.locator("#saved a").count(), 3);
      const download = p.waitForEvent("download");
      await p.click("#export-json");
      const file = await (await download).path();
      assert.equal(JSON.parse(await readFile(file)).length, 3);
      await p.locator("#saved button").first().click();
      await p.setInputFiles("#import", file);
      await p.waitForSelector("#saved .line:nth-child(3)");
      await p.setInputFiles("#import", {
        name: "unsafe.json",
        mimeType: "application/json",
        buffer: Buffer.from('[{"label":"x","path":"javascript:alert(1)"}]'),
      });
      await p.waitForFunction(() =>
        document.querySelector("#notice").textContent.includes("Invalid"),
      );
      await go("analytics/");
      assert((await p.locator(".chart a").count()) > 40);
      await go("about/");
      await go("updates/");
      assert.deepEqual(failures, []);
      console.log(engine.name(), "passed");
    } finally {
      await browser.close();
    }
  }
} finally {
  server.close();
}
