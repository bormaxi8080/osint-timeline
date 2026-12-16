const $ = (s) => document.querySelector(s),
  all = (s) => [...document.querySelectorAll(s)];
const root = document.body.dataset.root,
  params = new URLSearchParams(location.search);
const theme = () => document.documentElement.classList.toggle("light");
try {
  if (localStorage.getItem("timeline-theme") === "light") theme();
} catch {}
$("#theme").onclick = () => {
  let light = theme();
  try {
    localStorage.setItem("timeline-theme", light ? "light" : "dark");
  } catch {}
};
$("#focus")?.addEventListener("click", (e) => {
  e.target.textContent = document.body.classList.toggle("focus")
    ? "Exit read mode"
    : "Read mode";
});
$("#print")?.addEventListener("click", () => window.print());
for (let a of all(".copy"))
  a.onclick = async (e) => {
    try {
      await navigator.clipboard.writeText(a.href);
      a.textContent = "Copied";
      setTimeout(() => (a.textContent = "Copy link"), 1800);
    } catch {
      location.hash = a.hash;
    }
  };
if ($("#home-calendar")) {
  const periods = all("#home-calendar [data-period]");
  const month = $("#pick-month"),
    year = $("#pick-year");
  const prev = $("#prev-month"),
    next = $("#next-month"),
    latest = $("#latest-month");
  const last = periods.length - 1;
  let current = last;

  function showPeriod(index) {
    if (index < 0 || index > last) return;
    periods[current].hidden = true;
    current = index;
    periods[current].hidden = false;
    const [y, m] = periods[current].dataset.period.split("-");
    year.value = y;
    month.value = String(Number(m));
    for (const option of month.options) {
      option.disabled = !periods.some(
        (p) => p.dataset.period === y + "-" + option.value.padStart(2, "0"),
      );
    }
    prev.disabled = current === 0;
    next.disabled = latest.disabled = current === last;
    $("#calendar-link").href =
      root + "archive/?view=calendar&year=" + y + "&month=" + m;
  }
  function selectPeriod() {
    const wanted = year.value + "-" + month.value.padStart(2, "0");
    const index = periods.findIndex((p) => p.dataset.period >= wanted);
    showPeriod(index === -1 ? last : index);
  }
  month.onchange = year.onchange = selectPeriod;
  prev.onclick = () => showPeriod(current - 1);
  next.onclick = () => showPeriod(current + 1);
  latest.onclick = () => showPeriod(last);
  const grid = $(".calendar-grid");
  let start;
  grid.addEventListener(
    "touchstart",
    (e) => {
      start = e.touches.length === 1 ? e.touches[0] : null;
    },
    { passive: true },
  );
  grid.addEventListener(
    "touchend",
    (e) => {
      if (!start) return;
      const dx = e.changedTouches[0].clientX - start.clientX;
      const dy = e.changedTouches[0].clientY - start.clientY;
      start = null;
      if (Math.abs(dx) >= 48 && Math.abs(dx) > Math.abs(dy) * 1.5)
        showPeriod(current - Math.sign(dx));
    },
    { passive: true },
  );
  showPeriod(last);
  $(".calendar-controls").hidden = latest.hidden = false;
}
if ($("#editions")) {
  const modes = all("[data-view]"),
    year = $("#year"),
    month = $("#month");
  let view = modes.some((b) => b.dataset.view === params.get("view"))
    ? params.get("view")
    : "timeline";
  year.value = params.get("year") || "";
  month.value = params.get("month") || "";
  function refresh() {
    for (let b of modes)
      b.setAttribute("aria-pressed", b.dataset.view === view);
    $("#editions").className = view;
    $("#editions").hidden = view === "calendar";
    $("#months").hidden = view !== "calendar";
    const matches = (y, m) =>
      (!year.value || y == year.value) &&
      (!month.value || Number(m) === Number(month.value));
    let shown = 0;
    for (let el of all(".card")) {
      el.hidden = !matches(...el.dataset.date.split("-"));
      if (!el.hidden) shown++;
    }
    for (let el of all(".month"))
      el.hidden = !matches(el.dataset.year, el.dataset.month);
    $("#count").textContent = shown + " issue" + (shown === 1 ? "" : "s");
    const query = new URLSearchParams({ view });
    if (year.value) query.set("year", year.value);
    if (month.value) query.set("month", month.value);
    history.replaceState(null, "", "?" + query);
    all("nav a").forEach((a) => {
      if (a.pathname === location.pathname)
        a.search.includes("calendar") === (view === "calendar")
          ? a.setAttribute("aria-current", "page")
          : a.removeAttribute("aria-current");
    });
  }
  for (let b of modes)
    b.onclick = () => {
      view = b.dataset.view;
      refresh();
    };
  year.onchange = month.onchange = refresh;
  refresh();
}

$("#table-filter")?.addEventListener("input", (e) => {
  const term = e.target.value.trim().toLowerCase();
  let n = 0;
  for (const row of all("tbody tr")) {
    row.hidden = !row.textContent.toLowerCase().includes(term);
    if (!row.hidden) n++;
  }
  $("#matches").textContent = n + " matching entries";
});

for (const a of all(".chart a")) {
  const show = () => ($("#reading").textContent = a.title + " new resources");
  a.onfocus = show;
  a.onmouseenter = show;
}
const key = "osintech-timeline-v1";
let saved = new Map();
function valid(x) {
  if (
    !x ||
    typeof x.label !== "string" ||
    typeof x.path !== "string" ||
    x.label.length > 512 ||
    x.path.length > 5000
  )
    return false;
  const u = new URL(x.path, location.origin);
  return (
    u.origin === location.origin &&
    u.pathname.startsWith(root) &&
    /^(issues\/\d+|resources(\/[a-f0-9]{16})?|collections\/[a-z]+|search)\/$/.test(
      u.pathname.slice(root.length),
    ) &&
    x.path === u.pathname + u.search + u.hash
  );
}
try {
  for (const x of JSON.parse(localStorage.getItem(key) || "[]"))
    if (valid(x)) saved.set(x.path, x);
} catch {}
function persist() {
  try {
    localStorage.setItem(key, JSON.stringify([...saved.values()]));
  } catch {
    alert("Storage unavailable. Changes will last only for this page.");
  }
  refreshSaved();
}
function refreshSaved() {
  for (let b of all(".save")) {
    const query = b.id === "save-query";
    const path =
      location.pathname +
      (query
        ? location.search
        : b.dataset.anchor
          ? "#" + b.dataset.anchor
          : "");
    const label =
      b.dataset.label +
      (query
        ? " · " +
          ([...new URLSearchParams(location.search)]
            .map(([k, v]) => (k === "q" ? v : k + " " + v))
            .join(" · ") || "all")
        : "");
    b.dataset.normal ??= b.textContent;
    b.textContent = saved.has(path) ? "Saved ✓" : b.dataset.normal;
    b.setAttribute("aria-pressed", saved.has(path));
    b.onclick = () => {
      if (saved.has(path)) saved.delete(path);
      else saved.set(path, { path, label: label.slice(0, 500) });
      persist();
    };
  }
  const area = $("#saved");
  if (!area) return;
  area.replaceChildren();
  if (!saved.size) area.textContent = "No saved items yet.";
  for (const x of saved.values()) {
    const row = document.createElement("div"),
      a = document.createElement("a"),
      remove = document.createElement("button");
    row.className = "line";
    a.href = x.path;
    a.textContent = x.label;
    remove.textContent = "Remove";
    remove.onclick = () => {
      saved.delete(x.path);
      persist();
    };
    row.append(a, remove);
    area.append(row);
  }
}
document.addEventListener("query-updated", refreshSaved);
refreshSaved();
if ($("#saved")) {
  function download(ext, content) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([content], { type: "text/plain;charset=UTF-8" }),
    );
    a.download = "osintech-saved." + ext;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  $("#export-json").onclick = () =>
    download("json", JSON.stringify([...saved.values()], null, 2));
  $("#export-md").onclick = () =>
    download(
      "md",
      "# OSINTech Timeline\n\n" +
        [...saved.values()]
          .map(
            (x) =>
              "- [" +
              x.label.replace(/[<>\[\]\r\n\\]/g, " ") +
              "](<" +
              location.origin +
              x.path +
              ">)",
          )
          .join("\n"),
    );
  $("#import").onchange = async (e) => {
    try {
      const file = e.target.files[0];
      if (!file || file.size > 2500000) throw Error();
      const items = JSON.parse(await file.text());
      if (!Array.isArray(items) || !items.every(valid)) throw Error();
      for (const { label, path } of items) saved.set(path, { label, path });
      persist();
      $("#notice").textContent = "Backup merged.";
    } catch {
      $("#notice").textContent =
        "Invalid backup. Choose an OSINTech saved JSON file.";
    }
  };
}
