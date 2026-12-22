// No catalog download. Match row numbers, then read just the visible results
// from the same HTML pages that a reader opens.
const form = document.querySelector("#query");
const mode = form.dataset.index;
const catalog = mode === "resources";
const root = document.body.dataset.root;
const pages = document.body.dataset.pages;
const ru = document.documentElement.lang === "ru";
function facetLabel(name, value) {
  if (!ru) return value;
  const options = form.elements.namedItem(name).options;
  return [...options].find((o) => o.value === value)?.textContent || value;
}
const folder = root + "lookup/" + mode + "/";
const results = document.querySelector("#results");
const more = document.querySelector("#more");
const status = document.querySelector("#results-count");
const full = document.querySelector("#fulltext");
const version = form.dataset.version;
const pageSize = 15;
let revision = 0;

function el(parent, tag, text, path) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (path) node.href = pages + path;
  parent.append(node);
  return node;
}

const cache = new Map();
function load(path, html = false) {
  if (!cache.has(path)) {
    const job = fetch(path).then(async (response) => {
      if (!response.ok) throw Error("Missing search data");
      if (!html) return response.json();
      const template = document.createElement("template");
      template.innerHTML = await response.text();
      return template.content;
    });
    cache.set(path, job);
    job.catch(() => cache.delete(path));
    if (cache.size > 64) cache.delete(cache.keys().next().value);
  }
  return cache.get(path);
}

async function digest(key) {
  const bytes = new TextEncoder().encode(key);
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(hash, 0, 8)]
    .map((x) => x.toString(16).padStart(2, "0"))
    .join("");
}

function fragment(index, key) {
  const file = index.files[key];
  return file ? load(folder + file + ".json") : null;
}

async function positions(index, key) {
  const hash = await digest(key);
  const block = await fragment(index, hash.slice(0, 2));
  return block?.[hash] || [];
}

function rows(index, locations) {
  return new Set(locations.map((pos) => Math.floor(pos / index.stride)));
}

async function matchText(index, term) {
  const exact = term.startsWith('"');
  const words = term.match(/[\p{L}\p{N}]+/gu) || [];
  if (!words.length) return new Set();
  const lists = await Promise.all(
    words.map((word) => positions(index, "word:" + word)),
  );
  let starts = lists[0];
  if (
    !exact &&
    words.length === 1 &&
    words[0].length >= 3 &&
    words[0].length < 10
  ) {
    starts = starts.concat(await positions(index, "prefix:" + words[0]));
  }
  // Quoted phrases and punctuation-separated URLs must match consecutive words.
  for (let i = 1; i < lists.length; i++) {
    const offsets = new Set(lists[i]);
    starts = starts.filter((pos) => offsets.has(pos + i));
  }
  return rows(index, starts);
}

function filters(params) {
  const f = Object.fromEntries(params);
  f.terms = [];
  for (const x of (f.q || "").toLowerCase().match(/"[^"]+"|\S+/g) || []) {
    const op = x.match(/^(year|topic|type|domain|after|before|status):(.+)$/);
    if (op) f[op[1]] = op[2];
    else if (/^#\d+$/.test(x)) f.issue = Number(x.slice(1));
    else if (/^20\d\d$/.test(x)) f.year = x;
    else f.terms.push(x);
  }
  return f;
}

async function find(index, dates, f) {
  const masks = await Promise.all(f.terms.map((t) => matchText(index, t)));
  if (f.domain)
    masks.push(rows(index, await positions(index, "domain:" + f.domain)));
  for (const key of ["topic", "type", "status"]) {
    if (f[key]) masks.push(new Set(index.facets[key + ":" + f[key]] || []));
  }
  const groups = new Map();
  for (const ids of index.repeats) for (const id of ids) groups.set(id, ids);
  const found = [],
    seen = new Set();
  for (const [id, issue] of index.issues.entries()) {
    const date = dates.get(issue);
    if (
      (f.issue && issue !== f.issue) ||
      (f.year && !date.startsWith(f.year)) ||
      (f.after && date < f.after) ||
      (f.before && date > f.before) ||
      !masks.every((mask) => mask.has(id))
    )
      continue;
    const group = groups.get(id) || [id];
    if (seen.has(group[0])) continue;
    if (f.first && !dates.get(index.issues[group.at(-1)]).startsWith(f.first))
      continue;
    seen.add(group[0]);
    found.push({
      id,
      issue,
      date,
      count: group.length,
      mention: group.indexOf(id),
    });
  }
  return found;
}

function labels(index, key) {
  const labels = [];
  for (const [name, ids] of Object.entries(index.facets)) {
    if (name.startsWith(key + ":"))
      for (const id of ids) labels[id] = name.slice(key.length + 1);
  }
  return labels;
}

async function preview(parent, row, index, term) {
  const refs = await fragment(index, "r" + Math.floor(row.id / index.block));
  const ref = refs[row.id % index.block];
  const path = catalog ? "resources/" + ref + "/" : "issues/" + row.issue + "/";
  const link = path + (!catalog && ref ? "#" + ref : "");
  const heading = el(parent, "h3", "");
  const title = el(
    heading,
    "a",
    catalog ? (ru ? "Открыть ресурс →" : "Open resource →") : (ru ? "Выпуск №" : "Issue #") + row.issue,
    link,
  );
  const body = el(parent, "p", "");
  if (catalog)
    el(parent, "a", ru ? "Упоминаний: " + row.count + " · История →" : row.count + " mention(s) · View history →", path);
  const doc = await load(pages + path + "?preview=" + version, true);
  if (catalog) {
    title.textContent = doc.querySelector(".resource-name").textContent;
    body.textContent = doc.querySelectorAll("article section.box > p")[
      row.mention
    ].textContent;
  } else if (!ref) {
    body.textContent = doc.querySelector(".entry p")?.textContent || "";
  } else {
    const entry = doc.getElementById(ref);
    const copy = entry.cloneNode(true);
    copy.querySelector(".actions")?.remove();
    body.textContent = copy.textContent.trim();
    const section = [...doc.querySelectorAll("article h2, article h3")]
      .filter(
        (h) =>
          h.compareDocumentPosition(entry) & Node.DOCUMENT_POSITION_FOLLOWING,
      )
      .at(-1);
    if (section) title.textContent = section.textContent;
    for (const a of entry.querySelectorAll(".actions a")) {
      const target = a.getAttribute("href");
      if (target.startsWith(pages + "resources/"))
        el(
          parent,
          "a",
          a.textContent.split(" · ")[0] + (ru ? " · История ↗ " : " · History ↗ "),
          target.slice(pages.length),
        );
    }
  }
  const text = body.textContent;
  const start = Math.max(0, text.toLowerCase().indexOf(term) - 100);
  body.textContent =
    (start ? "…" : "") +
    text.slice(start, start + 410) +
    (text.length > start + 410 ? "…" : "");
}

async function pagefind(text, seq) {
  try {
    const pf = await import(root + "pagefind/pagefind.js");
    await pf.options({ baseUrl: root });
    const hits = await pf.search(text);
    const docs = await Promise.all(
      hits.results.slice(0, 12).map((hit) => hit.data()),
    );
    if (seq !== revision || !docs.length) return;
    const d = el(full, "details", "");
    el(
      d,
      "summary",
      ru ? "Выпуски и подборки: " + hits.results.length + " · Pagefind" : hits.results.length + " matching issues & collections · Pagefind",
    );
    for (const doc of docs) {
      const url = new URL(doc.url, location.origin);
      if (url.origin === location.origin && url.pathname.startsWith(root))
        el(
          d,
          "a",
          ru && doc.meta.title ? doc.meta.title.replace(/^Issue #/, "Выпуск №") : doc.meta.title || doc.url,
          url.pathname.slice(root.length) + url.hash,
        );
    }
  } catch {
    if (seq === revision)
      full.textContent = ru ? "Полнотекстовый поиск недоступен. Поиск по записям работает." : "Full-page search unavailable. Entry index active.";
  }
}

async function run() {
  const seq = ++revision;
  const params = new URLSearchParams(new FormData(form));
  for (const k of [...params.keys()]) if (!params.get(k)) params.delete(k);
  history.replaceState(
    null,
    "",
    location.pathname + (params.size ? "?" + params : ""),
  );
  document.dispatchEvent(new Event("query-updated"));
  const f = filters(params);
  document.querySelector("#first-date").textContent = f.first
    ? (ru ? "Первое упоминание: " : "First seen in ") + f.first
    : "";
  results.replaceChildren();
  full.replaceChildren();
  more.hidden = true;
  status.textContent = ru ? "Идёт поиск…" : "Searching…";
  if (
    !catalog &&
    f.terms.length &&
    Object.keys(f).every((k) => ["q", "terms"].includes(k))
  )
    pagefind(f.q, seq);
  try {
    const [index, issues] = await Promise.all([
      load(folder + "index.json?v=" + version),
      load(root + "issues.json?v=" + version),
    ]);
    const found = await find(
      index,
      new Map(issues.map((i) => [i.id, i.date])),
      f,
    );
    if (seq !== revision) return;
    const types = labels(index, "type"),
      states = labels(index, "status");
    status.textContent = found.length
      ? ru
        ? (catalog ? "Ресурсов: " : "Совпадений: ") + found.length.toLocaleString("ru")
        : found.length.toLocaleString("en") + (catalog ? " resources" : " matches")
      : ru ? "Ничего не найдено. Сократите запрос или сбросьте фильтры." : "No matches. Try fewer words or reset the filters.";
    let cursor = 0;
    function display() {
      for (const row of found.slice(cursor, cursor + pageSize)) {
        const card = el(results, "section", "");
        card.className = "box";
        el(
          card,
          "small",
          "#" +
            row.issue +
            " · " +
            row.date +
            " / " +
            facetLabel("type", types[row.id]) +
            (catalog ? " · " + facetLabel("status", states[row.id]) : ""),
        );
        preview(card, row, index, (f.terms[0] || "").replaceAll('"', "")).catch(
          () => {
            el(card, "p", ru ? "Не удалось показать описание. Обновите страницу." : "Preview unavailable. Reload to retry.");
          },
        );
      }
      cursor += pageSize;
      more.hidden = cursor >= found.length;
    }
    more.onclick = display;
    display();
  } catch {
    if (seq === revision)
      status.textContent =
        ru ? "Не удалось загрузить индекс. Обновите страницу." : "Unable to load this index. Reload the page to retry.";
  }
}

for (const [key, value] of new URLSearchParams(location.search)) {
  const field = form.elements.namedItem(key);
  if (field?.tagName) field.value = value;
}
form.onsubmit = (e) => {
  e.preventDefault();
  run();
};
form.onchange = (e) => {
  if (e.target.name !== "q") run();
};
run();
