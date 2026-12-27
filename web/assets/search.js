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

// Reviewed equivalence groups for discovery, never substitutions in issue text.
const glossary = [
  ["геолокация", "geolocation", "geoint", "geospatial"],
  ["распознавание лиц", "face recognition", "facial recognition"],
  ["оптическое распознавание текста", "ocr", "optical character recognition"],
  ["метаданные", "metadata"],
  ["спутниковые снимки", "satellite imagery", "satellite images"],
  ["распознавание речи", "speech recognition", "speech to text"],
  ["поиск по картинке", "reverse image search"],
  ["социальные сети", "social media", "socmint"],
];
const vocabulary = [...glossary.flat(), "magika", "telegram", "github", "google", "archivebox", "whatsapp", "openrefine"];
const examples = ["is:new", "is:repeated", "mentions:>3", "has:api", "-domain:github.com"];
const hints = [...examples, "first:2024", "last:2026", "org:google", "platform:linux",
  "license:mit", "has:github", "is:rediscovered", "domain:github.com",
  ...["topic", "type", "status"].flatMap((key) =>
    [...form.elements[key].options].slice(1).map(o => key + ":" + o.value)),
  ...vocabulary];
const input = form.elements.q;
const suggestions = document.querySelector("#suggestions");
function offer(container, label, query) {
  const button = el(container, "button", label);
  button.type = "button";
  button.onclick = () => {
    input.value = query();
    run();
  };
}
for (const hint of examples)
  offer(document.querySelector("#examples"), hint, () => (input.value.trim() + " " + hint).trim());
function autocomplete() {
  const list = document.querySelector("#query-options");
  list.replaceChildren();
  const value = input.value.toLowerCase();
  const space = value.lastIndexOf(" ") + 1;
  for (const hint of hints) {
    if (hint.startsWith(value)) el(list, "option", "").value = hint;
    else if (hint.startsWith(value.slice(space)))
      el(list, "option", "").value = input.value.slice(0, space) + hint;
    if (list.children.length >= 12) break;
  }
}
input.oninput = autocomplete;
autocomplete();

function distance(a, b) {
  let costs = Array.from({length: b.length + 1}, (_, i) => i);
  for (const ch of a) {
    const next = [costs[0] + 1];
    for (let j = 0; j < b.length; j++)
      next.push(Math.min(next[j] + 1, costs[j+1] + 1, costs[j] + Number(ch !== b[j])));
    costs = next;
  }
  return costs.at(-1);
}

function help(f) {
  for (const term of f.terms) {
    if (term.length < 4 || term.length > 32 || term.startsWith('"')) continue;
    const best = vocabulary.map(word => [distance(term, word), word]).sort((a,b) => a[0]-b[0])[0];
    if (best[0] && best[0] <= (term.length >= 6 ? 2 : 1)) {
      offer(suggestions, (ru ? "Возможно, " : "Try ") + best[1] + "?",
        () => f.q.toLowerCase().replace(term, best[1]));
      break;
    }
  }
  const clear = (q) => {
    for (const control of form.elements) if (control.name) control.value = "";
    return q;
  };
  if (f.terms.length)
    offer(suggestions, ru ? "Искать только первый термин" : "Search first term only", () => clear(f.terms[0]));
  offer(suggestions, ru ? "Показать всё" : "Show all", () => clear(""));
}

function filters(params) {
  const f = Object.fromEntries(params);
  f.terms = [];
  f.exclude = [];
  f.fields = [];
  const tokens = (f.q || "").toLowerCase().match(/-?"[^"]+"|\S+/g) || [];
  while (tokens.length) {
    const raw = tokens.shift();
    const negative = raw.startsWith("-");
    const x = negative ? raw.slice(1) : raw;
    const op = x.match(/^(year|topic|type|domain|after|before|status|is|mentions|first|last|org|platform|license|has):(.+)$/);
    if (op || /^#\d+$/.test(x) || /^20\d\d$/.test(x)) {
      const [, key, value] = op || (x.startsWith("#") ? [x,"issue",x.slice(1)] : [x,"year",x]);
      f.fields.push({key, value, negative});
    } else {
      let term = x;
      for (const phrase of vocabulary) {
        const words = phrase.split(" ");
        if (words.length > 1 && words[0] === x &&
            words.slice(1).every((w,i) => tokens[i] === w)) {
          tokens.splice(0, words.length - 1);
          term = phrase;
          break;
        }
      }
      (negative ? f.exclude : f.terms).push(term);
    }
  }
  for (const key of ["topic","type","status","after","before","first"])
    if (f[key]) f.fields.push({key, value:f[key], negative:false});
  f.resources = f.sort || f.fields.some(({key}) =>
    ["is","mentions","first","last","org","platform","license","has"].includes(key));
  return f;
}

function variants(term) {
  return glossary.find(group => group.includes(term)) || [term];
}

async function find(index, dates, f) {
  const tests = [];
  async function textTest(term, negative) {
    const matches = await Promise.all(variants(term).map(t => matchText(index, t)));
    tests.push(row => matches.some(mask => mask.has(row.id)) !== negative);
  }
  await Promise.all([
    ...f.terms.map(t => textTest(t, false)),
    ...f.exclude.map(t => textTest(t, true)),
    ...f.fields.map(async ({key, value, negative}) => {
      let test;
      if (key === "mentions") {
        const parts = value.match(/^(>=|<=|>|<|=)?(\d+)$/);
        const n = Number(parts?.[2]);
        test = ({count}) => ({"<":count<n, ">":count>n, "<=":count<=n, ">=":count>=n,
          "=":count===n})[parts?.[1] || "="];
      } else if (key === "issue") test = row => row.issue === Number(value);
      else if (key === "year") test = row => row.date.startsWith(value);
      else if (key === "after") test = row => row.date >= value;
      else if (key === "before") test = row => row.date <= value;
      else if (key === "first" || key === "last") test = row => row[key].startsWith(value);
      else {
        const field = key + ":" + value;
        const mask = ["topic","type","status"].includes(key)
          ? new Set(index.facets[field] || [])
          : rows(index, await positions(index, field));
        test = row => mask.has(row.id);
      }
      tests.push(row => test(row) !== negative);
    }),
  ]);
  const groups = new Map();
  for (const ids of index.repeats) for (const id of ids) groups.set(id, ids);
  const found = [], seen = new Set();
  for (const [id, issue] of index.issues.entries()) {
    const group = groups.get(id) || [id];
    if (seen.has(group[0])) continue;
    const row = { id, issue, date: dates.get(issue), count: group.length,
      first: dates.get(index.issues[group.at(-1)]), last: dates.get(index.issues[group[0]]),
      mention: group.indexOf(id) };
    if (!tests.every(test => test(row))) continue;
    seen.add(group[0]);
    found.push(row);
  }
  if (f.sort === "mentions") found.sort((a,b) => b.count - a.count);
  if (f.sort === "first") found.sort((a,b) => a.first.localeCompare(b.first));
  if (f.sort === "last") found.sort((a,b) => b.last.localeCompare(a.last));
  return found;
}

function highlight(node, terms) {
  const text = node.textContent;
  if (!terms.length) return;
  const lower = text.toLowerCase();
  let offset = 0;
  node.replaceChildren();
  while (offset < text.length) {
    let start = text.length, length = 0;
    for (const term of terms) {
      const pos = lower.indexOf(term, offset);
      if (pos >= 0 && pos < start) {
        start = pos;
        length = term.length;
      }
    }
    node.append(text.slice(offset, start));
    if (length) el(node, "mark", text.slice(start, start + length));
    offset = start + length;
  }
}

const selected = new Map();
function compare() {
  const panel = document.querySelector("#comparison");
  panel.hidden = !selected.size;
  panel.replaceChildren();
  const picks = el(panel, "div", "");
  picks.className = "bar";
  el(picks, "strong", (ru ? "Сравнение · " : "Compare · ") + selected.size + "/5");
  for (const [path, item] of selected) {
    const remove = el(picks, "button", item.name + " ×");
    remove.onclick = () => {
      selected.delete(path);
      compare();
    };
  }
  for (const box of results.querySelectorAll("[data-pick]")) {
    box.checked = selected.has(box.dataset.pick);
    box.disabled = !box.checked && selected.size >= 5;
  }
  if (selected.size < 2) {
    el(panel, "p", ru ? "Выберите ещё один ресурс. Можно сменить запрос." : "Pick another resource, even from a different query.");
    return;
  }
  const holder = el(panel, "div", "");
  holder.tabIndex = 0;
  const table = el(holder, "table", "");
  const head = el(table, "tr", "");
  el(head, "th", ru ? "Ресурс" : "Resource");
  for (const [path, item] of selected)
    el(el(head, "th", ""), "a", item.name, path);
  const labels = ru ? ["Возможности", "Доступность", "История · упоминания", "Лицензия", "Платформы"] :
    ["Features", "Availability", "History · mentions", "License", "Platforms"];
  labels.forEach((label, i) => {
    const tr = el(table, "tr", "");
    el(tr, "th", label).scope = "row";
    for (const item of selected.values())
      el(tr, "td", item.values[i] || (ru ? "Нет данных" : "Unknown"));
  });
}

function addPick(parent, path, name, doc, row) {
  const label = el(parent, "label", "");
  const box = el(label, "input", "");
  box.type = "checkbox";
  box.dataset.pick = path;
  box.checked = selected.has(path);
  box.disabled = !box.checked && selected.size >= 5;
  label.append(ru ? " Сравнить" : " Compare");
  const meta = doc.querySelector("article").dataset;
  const field = key => {
    const value = doc.querySelector('dd[data-field="' + key + '"]')?.cloneNode(true);
    value?.querySelector(".citation")?.remove();
    return value?.textContent.trim();
  };
  const features = [meta.type, field("Interface"), field("Pricing"),
    doc.querySelector("article section.box > p").textContent.slice(0, 180)].filter(Boolean).join(" · ");
  const values = [features, meta.status, row.first + " → " + row.last + " · " + row.count,
    field("License"), field("Platforms")];
  box.onchange = () => {
    if (box.checked) selected.set(path, {name, values});
    else selected.delete(path);
    compare();
  };
}

function labels(index, key) {
  const labels = [];
  for (const [name, ids] of Object.entries(index.facets)) {
    if (name.startsWith(key + ":"))
      for (const id of ids) labels[id] = name.slice(key.length + 1);
  }
  return labels;
}

async function preview(parent, row, index, terms) {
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
    addPick(parent, path, title.textContent, doc, row);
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
  const lower = text.toLowerCase();
  const hit = terms.find(term => lower.includes(term));
  const start = hit ? Math.max(0, lower.indexOf(hit) - 100) : 0;
  body.textContent =
    (start ? "…" : "") +
    text.slice(start, start + 410) +
    (text.length > start + 410 ? "…" : "");
  highlight(title, terms);
  highlight(body, terms);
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
  if (!catalog && f.resources) {
    location.replace(pages + "resources/?" + params);
    return;
  }
  suggestions.replaceChildren();
  const terms = [...new Set(f.terms.flatMap(variants).map(t => t.replaceAll('"', "")).filter(Boolean))];
  const expanded = terms.filter(t => !f.terms.includes(t) && vocabulary.includes(t));
  if (expanded.length) el(suggestions, "small", (ru ? "Также ищем · " : "Also matching · ") + expanded.join(", "));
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
    !f.fields.length && !f.exclude.length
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
    if (!found.length) help(f);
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
        if (catalog && f.sort)
          el(card, "small", " · " + row.first + " → " + row.last + " · ×" + row.count);
        preview(card, row, index, terms).catch(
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
