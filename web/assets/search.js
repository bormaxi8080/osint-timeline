const form = document.querySelector("#query"),
  mode = form.dataset.index;
const root = document.body.dataset.root,
  results = document.querySelector("#results"),
  more = document.querySelector("#more"),
  status = document.querySelector("#results-count"),
  full = document.querySelector("#fulltext");
const q = new URLSearchParams(location.search);
for (const [key, value] of q)
  if (form.elements.namedItem(key)?.tagName)
    form.elements.namedItem(key).value = value;
let excerpt = (s) => s.slice(0, 410);
let items = [],
  limit,
  found = [],
  revision = 0;
function el(parent, tag, text, url) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (url) node.href = url;
  parent.append(node);
  return node;
}
function display() {
  for (const { r, m } of found.slice(limit, limit + 30)) {
    const a = el(results, "section", "");
    a.className = "box";
    el(
      a,
      "small",
      m
        ? "#" + m.issue + " · " + m.date + " / " + r.type + " · " + r.status
        : "#" + r.issue + " · " + r.date + " / " + r.type,
    );
    const path = m ? "resources/" + r.id + "/" : r.path;
    el(el(a, "h3", ""), "a", m ? r.name : r.title, root + path);
    el(a, "p", excerpt((m || r).text));
    if (m)
      el(
        a,
        "a",
        r.mentions.length + " mention(s) · View history →",
        root + path,
      );
    else
      for (const [idx, id] of (r.resources || []).entries())
        el(
          a,
          "a",
          r.domains[idx] + " · History ↗ ",
          root + "resources/" + id + "/",
        );
  }
  limit += 30;
  more.hidden = limit >= found.length;
}
async function pagefind(text, seq) {
  if (mode !== "search" || !text) return;
  try {
    const pf = await import(root + "pagefind/pagefind.js");
    await pf.options({ baseUrl: root });
    const hits = await pf.search(text);
    const docs = await Promise.all(
      hits.results.slice(0, 12).map((x) => x.data()),
    );
    if (seq !== revision || !docs.length) return;
    const d = el(full, "details", "");
    el(
      d,
      "summary",
      hits.results.length + " matching issues & collections · Pagefind",
    );
    for (let doc of docs) el(d, "a", doc.meta.title || doc.url, doc.url);
  } catch {
    if (seq === revision)
      full.textContent = "Full-page search unavailable. Entry index active.";
  }
}
function run() {
  const params = new URLSearchParams(new FormData(form));
  for (const k of [...params.keys()]) if (!params.get(k)) params.delete(k);
  history.replaceState(
    null,
    "",
    location.pathname + (params.size ? "?" + params : ""),
  );
  document.dispatchEvent(new Event("query-updated"));
  const f = Object.fromEntries(params),
    terms = [];
  document.querySelector("#first-date").textContent = f.first
    ? "First seen in " + f.first
    : "";
  for (let x of (f.q || "").toLowerCase().match(/"[^"]+"|\S+/g) || []) {
    const op = x.match(/^(year|topic|type|domain|after|before|status):(.+)$/);
    if (op) f[op[1]] = op[2];
    else if (/^#\d+$/.test(x)) f.issue = Number(x.slice(1));
    else if (/^20\d\d$/.test(x)) f.year = x;
    else terms.push(x.replaceAll('"', ""));
  }
  excerpt = (s) => {
    const idx = terms.length ? s.toLowerCase().indexOf(terms[0]) : 0;
    const start = Math.max(0, idx - 100);
    return (
      (start ? "…" : "") +
      s.slice(start, start + 410) +
      (s.length > start + 410 ? "…" : "")
    );
  };
  revision++;
  full.replaceChildren();
  if (Object.keys(f).every((k) => k === "q") && terms.length)
    pagefind(f.q, revision);
  function match(r, m) {
    const e = m || r;
    if (
      (f.issue && f.issue !== e.issue) ||
      (f.year && !e.date.startsWith(f.year)) ||
      (f.after && e.date < f.after) ||
      (f.before && e.date > f.before)
    )
      return false;
    if (
      f.domain &&
      !(m ? [m.url] : r.urls || []).some((x) => {
        try {
          let h = new URL(x).hostname;
          return h === f.domain || h.endsWith("." + f.domain);
        } catch {
          return false;
        }
      })
    )
      return false;
    if (!terms.length) return true;
    const hay = [
      r.title,
      r.name,
      e.date,
      e.text,
      m?.url,
      ...(r.urls || []),
      ...r.topics,
    ]
      .join(" ")
      .toLowerCase();
    return terms.every((t) => hay.includes(t));
  }
  found = [];
  for (const r of items) {
    if (
      (f.topic && !r.topics.includes(f.topic)) ||
      (f.type && r.type !== f.type) ||
      (f.status && !(r.status === f.status || r.statuses?.includes(f.status)))
    )
      continue;
    if (r.mentions) {
      if (f.first && !r.mentions.at(-1).date.startsWith(f.first)) continue;
      const m = r.mentions.find((m) => match(r, m));
      if (m) found.push({ r, m });
    } else if (match(r)) found.push({ r });
  }
  limit = 0;
  results.replaceChildren();
  status.textContent = found.length
    ? found.length.toLocaleString("en") +
      " " +
      (mode === "resources" ? "resources" : "matches")
    : "No matches. Try fewer words or reset the filters.";
  display();
}
more.onclick = display;
try {
  const response = await fetch(root + mode + ".json");
  if (!response.ok) throw Error();
  items = await response.json();
  form.onsubmit = (e) => {
    e.preventDefault();
    run();
  };
  form.onchange = run;
  run();
} catch {
  status.textContent = "Unable to load this index. Reload the page to retry.";
}
