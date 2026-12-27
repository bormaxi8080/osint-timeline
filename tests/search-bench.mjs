// Cold navigations on the local static server. Include document, assets and previews.
export async function measure(browser, base, engine) {
  const mobile = engine === "webkit";
  for (const query of ["org:google has:api", "геолокация", "is:repeated"]) {
    const samples = [];
    for (let i = 0; i < 3; i++) {
      const page = await browser.newPage({
        viewport: {width: mobile ? 390 : 1320, height: 870},
        isMobile: mobile,
      });
      const requests = [];
      page.on("request", request => requests.push(request));
      await page.goto(base + "resources/?q=" + encodeURIComponent(query));
      await page.waitForFunction(() => {
        const cards = document.querySelectorAll("#results .box");
        return cards.length && [...cards].every(card => card.querySelector("[data-pick]") && card.querySelector("p").textContent);
      });
      const ms = Math.round(await page.evaluate(() => performance.now()));
      const sizes = await Promise.all(requests.map(async request => {
        const response = await request.response();
        if (!response?.ok()) throw Error(request.url());
        await response.finished();
        return (await request.sizes()).responseBodySize;
      }));
      samples.push([ms, requests.length, sizes.reduce((a,b) => a+b, 0)]);
      await page.close();
    }
    console.log(engine, query, "median ms, requests, body bytes",
      [0,1,2].map(k => samples.map(row => row[k]).sort((a,b) => a-b)[1]));
  }
}
