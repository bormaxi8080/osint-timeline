import { chromium, webkit } from "playwright";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, resolve } from "node:path";

const server = createServer(async (req, res) => {
  let path = new URL(req.url, "http://localhost").pathname;
  if (!path.startsWith("/")) return res.writeHead(404).end();
  let file = resolve(
    "_site",
    path.slice("/".length) +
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
const base = "http://127.0.0.1:" + server.address().port + "/";
try {
  for (let engine of [chromium, webkit]) {
    const browser = await engine.launch(
      engine === chromium && process.env.CHROME
        ? { executablePath: process.env.CHROME }
        : {},
    );
    try {
      if (process.env.SEARCH_BENCH) {
        const { measure } = await import("./search-bench.mjs");
        await measure(browser, base, engine.name());
        continue;
      }
      const p = await browser.newPage({
        viewport: { width: engine === webkit ? 390 : 1320, height: 870 },
      });
      p.setDefaultTimeout(12000);
      const failures = [];
      const requests = new Set();
      p.on("request", (r) => requests.add(new URL(r.url()).pathname));
      p.on("pageerror", (err) => failures.push(String(err)));
      p.on("response", (r) => {
        if (r.status() >= 400) failures.push(r.url());
      });
      async function checkTabs() {
        const wrong = await p.evaluate(() => {
          const root = document.body.dataset.root;
          const canonical = document.querySelector('link[rel="canonical"]');
          const siteOrigin = new URL(canonical.href).origin;
          return [...document.links]
            .filter((a) => {
              if (!["http:", "https:"].includes(a.protocol)) return false;
              const internal =
                (a.origin === location.origin || a.origin === siteOrigin) &&
                (a.pathname === root.slice(0, -1) ||
                  a.pathname.startsWith(root));
              return internal
                ? Boolean(a.target)
                : a.target !== "_blank" ||
                    !a.relList.contains("noopener") ||
                    !a.relList.contains("noreferrer");
            })
            .map((a) => a.href);
        });
        assert.deepEqual(wrong, [], "Unexpected link target on " + p.url());
      }
      async function go(path) {
        await p.goto(base + path);
        await checkTabs();
        assert(
          await p.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth + 1,
          ),
          "overflow " + path,
        );
      }
      async function checkFooter(language, destination) {
        const link = p.locator("footer a[hreflang]");
        assert.equal(await link.innerText(), language);
        assert.equal(await link.getAttribute("href"), "/" + destination);
        const a = await link.boundingBox();
        const b = await p.locator("footer .support img").boundingBox();
        assert(a && b && b.width > 0 && b.height > 0);
        assert(b.x - a.x - a.width >= 16, "Footer controls need a gap");
        assert(Math.abs(a.y + a.height / 2 - b.y - b.height / 2) < 2);
        const footer = await p.locator("footer").boundingBox();
        assert(Math.abs(a.x + b.x + b.width - 2 * footer.x - footer.width) < 3,
          "Center the language and support links as a group");
        const links = await p.locator("footer .bar").boundingBox();
        assert(links.y - b.y - b.height >= 16);
        if (process.env.PREVIEW)
          await p.locator("footer").screenshot({
            path: "../footer-" + engine.name() + "-" + language + ".png",
          });
      }
      await go("");
      await p.locator("footer a[hreflang=ru]").click();
      await p.waitForURL(base + "ru/");
      await checkTabs();
      await checkFooter("English", "");
      assert.equal(await p.locator("html").getAttribute("lang"), "ru");
      assert.equal(await p.locator("nav [aria-current]").innerText(), "Главная");
      assert.equal(await p.locator(".gallery .card").count(), 8);
      assert.equal(await p.locator("#home-calendar [data-period]:visible").count(), 1);
      assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      await p.locator(".eyebrow a[hreflang=en]").click();
      await p.waitForURL(base);
      assert.equal(await p.locator("html").getAttribute("lang"), "en");
      const issues = JSON.parse(await readFile("_site/issues.json"));
      const latest = issues[0];
      await go("");
      await checkFooter("Русский", "ru/");
      assert.equal(
        await p.locator(".latest").getAttribute("href"),
        "/issues/" + latest.id + "/",
      );
      const recent = p.locator(".split .gallery .card");
      assert.deepEqual(
        await recent.evaluateAll((cards) => cards.map((card) => card.pathname)),
        issues
          .slice(1, 9)
          .map(({ id }) => "/issues/" + id + "/"),
      );
      const columns = engine === webkit ? 2 : 4;
      const rows = await recent.evaluateAll((cards) =>
        cards.map((card) => card.getBoundingClientRect().top),
      );
      assert.equal(rows.length, 8);
      assert.equal(new Set(rows).size, 8 / columns);
      for (const top of new Set(rows)) {
        assert.equal(rows.filter((y) => y === top).length, columns);
      }
      if (process.env.PREVIEW)
        await p.screenshot({ path: "../" + engine.name() + ".png" });
      const visiblePeriod = () =>
        p
          .locator("#home-calendar [data-period]:visible")
          .getAttribute("data-period");
      assert.equal(await visiblePeriod(), latest.date.slice(0, 7));
      assert(await p.isDisabled("#next-month"));
      assert.equal(
        await p.locator("#home-calendar .days a").count(),
        issues.length,
      );
      await p.click("#prev-month");
      await p.selectOption("#pick-year", "2024");
      await p.selectOption("#pick-month", "1");
      await p.click("#prev-month");
      assert.equal(await visiblePeriod(), "2023-12");
      await p.click("#next-month");
      assert.equal(await visiblePeriod(), "2024-01");
      await p.selectOption("#pick-month", "2");
      assert.equal(
        await p
          .locator('#home-calendar a[aria-label^="2024-02-29"]')
          .getAttribute("href"),
        "/issues/47/",
      );
      assert.equal(
        await p.locator("#calendar-link").getAttribute("href"),
        "/archive/?view=calendar&year=2024&month=02",
      );

      // Open a real tab, but intercept the destination in CI.
      async function expectNewTab(link, expected) {
        const original = p.url();
        assert.equal(await link.getAttribute("href"), expected);
        await p.context().route(expected.split("#")[0], (route) =>
          route.fulfill({
            contentType: "text/html",
            body: "External destination",
          }),
        );
        const opened = p.context().waitForEvent("page", { timeout: 10000 });
        await link.click();
        const popup = await opened;
        await popup.waitForURL(expected, { timeout: 10000 });
        assert.equal(await popup.evaluate(() => window.opener === null), true);
        await popup.close();
        assert.equal(p.url(), original);
      }
      await expectNewTab(
        p.getByRole("link", { name: /Subscribe via Substack/ }),
        "https://osintech.substack.com/subscribe",
      );
      assert.equal(await visiblePeriod(), "2024-02");
      await p.selectOption("#pick-year", "2023");
      assert.equal(await visiblePeriod(), "2023-04");
      assert(await p.isDisabled("#prev-month"));
      await p.click("#latest-month");
      assert.equal(await visiblePeriod(), latest.date.slice(0, 7));
      if (process.env.PREVIEW)
        await p
          .locator("#home-calendar")
          .screenshot({ path: "../calendar-" + engine.name() + ".png" });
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
      await go("issues/192/");
      for (const selector of [
        "article .bar a",
        'article .bar a[href*="substack.com/p/"]',
        '.entry a[href^="https://"]:not(.actions a)',
        "footer .support",
      ]) {
        const link = p.locator(selector).first();
        await expectNewTab(link, await link.getAttribute("href"));
      }
      await p.locator('main a[href="../191/"]').click();
      await p.waitForURL(base + "issues/191/");
      assert.equal(p.context().pages().length, 1);
      await go("search/?q=Magika");
      await p.waitForSelector("#results a");
      await p
        .locator("#results p")
        .filter({ hasText: /magika/i })
        .first()
        .waitFor();
      await p.waitForSelector("#fulltext summary");
      assert((await p.locator("#results").innerText()).includes("#105"));
      await p.click("#fulltext summary");
      await checkTabs();
      assert(
        (
          await p.locator("#fulltext a").first().getAttribute("href")
        ).startsWith("/"),
      );
      await go("search/?q=%22Detect+file+content+types%22+%2347");
      await p
        .locator("#results p")
        .filter({ hasText: /Detect file content types/i })
        .first()
        .waitFor();
      assert.match(
        await p.locator("#results h3 a").first().getAttribute("href"),
        /issues\/47\/#e-/,
      );
      await go("resources/?q=github.com/google/magika");
      await p
        .locator("#results h3 a")
        .filter({ hasText: /magika/i })
        .first()
        .waitFor();
      const blocks = [...requests].filter((path) =>
        path.includes("/lookup/resources/"),
      );
      assert(blocks.length > 1 && blocks.length <= 8);
      assert.equal(await p.locator("#results h3").count(), 1);
      await go(
        "resources/?q=magi+domain:github.com+%2347&first=2024-02&after=2024-02-29&before=2024-02-29",
      );
      await p
        .locator("#results p")
        .filter({ hasText: /Detect file content types/i })
        .first()
        .waitFor();
      assert.match(
        await p.locator("#results small").first().innerText(),
        /#47/,
      );
      await p.click("#results h3 a");
      await p.waitForSelector("article h2");
      assert((await p.locator("article").innerText()).includes("#47"));
      const original = p.getByRole("link", { name: /Original link/ }).first();
      await expectNewTab(original, "https://github.com/google/magika");
      const markdown = p.getByRole("link", { name: /Markdown · L/ }).first();
      const destination = await markdown.getAttribute("href");
      assert.match(destination, /\.md#L\d+$/);
      await expectNewTab(markdown, destination);
      await go("issues/47/");
      assert(
        (
          await p.locator("article .bar a").nth(1).getAttribute("href")
        ).startsWith("https://osintech.substack.com/p/"),
      );
      await go("health/");
      assert((await p.locator(".box").count()) >= 3);
      await go("collections/");
      assert.equal(await p.locator(".grid a").count(), 12);
      for (const prefix of ["", "ru/"]) {
        await go(prefix + "collections/datascience/");
        assert.equal(await p.locator("tbody tr").count(), 83);
        assert.equal(await p.locator(".collection table").count(), 11);
        await p.selectOption("#source-filter", "example");
        assert.equal(await p.locator("tbody tr:visible").count(), 11);
        await p.selectOption("#source-filter", "issue");
        assert.equal(await p.locator("tbody tr:visible").count(), 7);
        await p.fill("#table-filter", "OpenRefine");
        assert.equal(await p.locator("tbody tr:visible").count(), 1);
        assert.match(await p.locator("tbody tr:visible td").nth(1).innerText(),
          prefix ? /написания/ : /spelling/);
        const switchUrl = await p.locator("a[hreflang]").first().getAttribute("href");
        assert(switchUrl.includes("source=issue") && switchUrl.includes("filter=OpenRefine"));
      }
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
      await p.click("#more");
      assert.equal(await p.locator("#results .box").count(), 30);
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
      assert.deepEqual(
        await p
          .locator("a[download]")
          .evaluateAll((links) =>
            links.map((a) => a.pathname.split("/").pop()).sort(),
          ),
        ["atom.xml", "feed.json", "issues.bib", "rss.xml"],
      );
      await go("updates/");
      const ruBase = base + "ru/";
      await p.click("footer a[hreflang=ru]");
      await p.waitForURL(ruBase + "updates/");
      await p.goto(base);
      await p.waitForURL(ruBase);
      await p.click("nav a[href$='archive/']");
      await p.click('[data-view="calendar"]');
      await p.selectOption("#year", "2024");
      await p.selectOption("#month", "02");
      await p.reload();
      assert.equal(await p.locator("#year").inputValue(), "2024");
      assert.equal(await p.locator("footer [hreflang=en]").getAttribute("href"),
        "/archive/?view=calendar&year=2024&month=02");
      await p.click('#months a[aria-label^="2024-02-29"]');
      await p.waitForURL(ruBase + "issues/47/");
      assert.equal(await p.locator("#focus").innerText(), "Режим чтения");
      await go("ru/search/?q=Magika");
      await p.waitForSelector("#fulltext summary");
      await p.waitForSelector("#results .box p:not(:empty)");
      assert.match(await p.locator("#results-count").innerText(), /Совпадений/);
      assert((await p.locator("#fulltext a").first().getAttribute("href")).startsWith("/ru/"));
      await p.click("footer a[hreflang=en]");
      await p.waitForURL(base + "search/?q=Magika");
      await p.waitForSelector("#fulltext summary");
      await go("ru/resources/?q=github.com/google/magika");
      await p.click("#results h3 a");
      assert(p.url().startsWith(ruBase + "resources/"));
      await p.click("section.box a[href*='/issues/']");
      await p.waitForURL(/\/ru\/issues\/\d+\/#e-/);
      const issueURL = p.url();
      await p.click("footer a[hreflang=en]");
      await p.waitForURL(issueURL.replace(ruBase, base));
      await go("ru/saved/");
      assert.equal(await p.locator("#saved a").count(), 3);
      assert(await p.locator("#saved a").evaluateAll((links) =>
        links.every((a) => a.pathname.startsWith("/ru/"))));
      await go("ru/collections/telegram/");
      assert.match(await p.locator(".collection h1").innerText(), /инструменты/);
      await p.fill("#table-filter", "TGStat");
      await p.click("footer a[hreflang=en]");
      await p.waitForURL(base + "collections/telegram/?filter=TGStat");
      assert.equal(await p.inputValue("#table-filter"), "TGStat");
      for (const path of ["collections/", "collections/telegram/", "analytics/",
                          "health/", "about/#downloads", "updates/"]) {
        await go("ru/" + path);
        assert.equal(await p.locator("html").getAttribute("lang"), "ru");
      }
      // Exercise an actual alternate ID in both directions, including old backups.
      const aliases = await p.evaluate(() => JSON.parse(document.body.dataset.moved));
      const [oldID, currentID] = Object.entries(aliases)[0];
      const oldPath = "/resources/" + oldID + "/";
      const currentPath = "/resources/" + currentID + "/";
      for (const prefix of ["", "/ru"]) {
        await p.goto(base.slice(0, -1) + prefix + oldPath + "?via=test#history");
        await p.waitForURL(base.slice(0, -1) + prefix + currentPath + "?via=test#history");
      }
      await go("ru/saved/");
      await p.setInputFiles("#import", {
        name: "legacy.json", mimeType: "application/json",
        buffer: Buffer.from(JSON.stringify([
          { label: "Legacy", path: "/osint-timeline" + oldPath },
          { label: "Same", path: currentPath },
        ])),
      });
      await p.waitForSelector('#saved a[href="/ru' + currentPath + '"]');
      assert.equal(await p.locator("#saved a").count(), 4);
      await p.evaluate((path) => {
        localStorage.setItem("osintech-timeline-v1", JSON.stringify([{ label: "Old", path }]));
      }, oldPath);
      await go(currentPath.slice(1));
      assert.equal(await p.locator(".save").first().getAttribute("aria-pressed"), "true");
      for (const prefix of ["", "ru/"]) {
        await go(prefix + "issues/105/");
        const stats = p.locator(".issue-stats");
        const counts = await stats.locator("dd").allTextContents();
        assert.equal(counts.length, 4);
        assert(Number(counts[2]) >= 1 && Number(counts[3]) >= 1);
        const total = counts.slice(0, 3).reduce((sum, n) => sum + Number(n), 0);
        assert((await stats.locator("strong").innerText()).endsWith("· " + total));
        await stats.locator("summary").click();
        assert.match(await stats.innerText(), /180/);
        await go(prefix + "resources/f9d32508e24f9cfb/");
        assert.match(await p.locator(".profile").innerText(), /Apache-2.0/);
        assert.match(await p.locator(".inferred").innerText(), prefix ? /архива/ : /archive/);
        assert.equal(await p.locator('a.stamp[href*="python-v0.6.1"]').count(), 1);
        await p.locator(".changes summary").first().click();
        assert(await p.locator(".changes ins").first().isVisible());
        await go(prefix + "resources/4a925ee01de97881/");
        assert.equal(await p.locator('a[href="https://github.com/yamadashy/repopack"]').count(), 2);
        await go(prefix + "resources/e613d35c39dc2023/");
        assert.match(await p.locator("article").innerText(), /KrillinAI/);
        await go(prefix + "resources/60c94505a67998df/");
        assert.equal(await p.locator('a[href$="/resources/da03a413997783b7/"]').count(), 1);
      }
      for (const prefix of ["", "ru/"]) {
        const query = async (q) => {
          await go(prefix + "resources/?q=" + encodeURIComponent(q));
          await p.waitForSelector("#results [data-pick]");
        };
        await query("org:google has:api has:github first:2024 last:2025 mentions:>1 is:new");
        assert.match(await p.locator("#results small").first().innerText(), /#47/);
        await p.locator("[data-pick]").first().check();
        await p.fill('[name=q]', "platform:lin");
        assert(await p.locator('option[value="platform:linux"]').count());
        await p.fill('[name=q]', "platform:linux");
        await p.click("#query .primary");
        await p.waitForURL(/platform%3Alinux/);
        await p.waitForSelector("#results [data-pick]");
        await p.locator("[data-pick]").first().check();
        assert.match(await p.locator("#comparison table").innerText(), /Apache-2.0/);
        assert.match(await p.locator("#comparison table").innerText(), /Linux/);
        await p.selectOption("[name=sort]", "mentions");
        await p.waitForSelector("#results [data-pick]");
        assert(p.url().includes("sort=mentions"));
        await query("license:mit");
        await p.goto(base + prefix + "search/?q=mentions%3A%3E1&sort=first");
        await p.waitForURL(base + prefix + "resources/?q=mentions%3A%3E1&sort=first");
        for (const sort of ["first", "last", "mentions"]) {
          await p.selectOption("[name=sort]", sort);
          await p.waitForSelector("#results [data-pick]");
          const values = (await p.locator("#results .box small:nth-of-type(2)").allTextContents())
            .map(text => text.match(/(\d{4}-\d\d-\d\d) → (\d{4}-\d\d-\d\d) · ×(\d+)/))
            .map(m => sort === "first" ? m[1] : sort === "last" ? m[2] : Number(m[3]));
          assert(values.length > 1);
          assert(values.every((v,i) => !i || (sort === "first" ? v >= values[i-1] : v <= values[i-1])));
        }
        await query("is:repeated");
        const picks = p.locator("[data-pick]");
        await picks.nth(5).waitFor();
        for (let i = 0; i < 5; i++) await picks.nth(i).check();
        assert(await picks.nth(5).isDisabled());
        await p.locator("#comparison button").first().click();
        assert(await picks.nth(5).isEnabled());
        assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
        await query("magika is:rediscovered");
        assert.match(await p.locator("#results small").first().innerText(), /#105/);
        await go(prefix + "resources/?q=org:google+-domain:github.com");
        await p.waitForSelector("#suggestions button");
        assert.equal(await p.locator("#results h3").count(), 0);
        await go(prefix + "resources/?q=magkia");
        await p.locator("#suggestions button").filter({hasText:/magika/i}).click();
        await p.waitForSelector("#results mark");
        for (const [term, variants] of [
          ["геолокация", ["geolocation", "geoint", "geospatial"]],
          ["распознавание лиц", ["face recognition", "facial recognition"]],
        ]) {
          await query(term);
          const count = await p.locator("#results-count").innerText();
          await p.waitForSelector("#results mark");
          for (const variant of variants) {
            await query(variant);
            assert.equal(await p.locator("#results-count").innerText(), count);
          }
        }
      }
      await go("issues/148/#e-577b9180c30542d3-148");
      assert.match(await p.locator(".entry:target").innerText(), /Camoufox/i);
      for (const path of requests) {
        assert.doesNotMatch(
          path,
          /\/(resources\.json|search\.json|mentions\.csv|resources\.md|bookmarks\.html)$/,
        );
      }
      assert.deepEqual(failures, []);
      console.log(engine.name(), "passed");
    } finally {
      await browser.close();
    }
  }
} finally {
  server.close();
}
