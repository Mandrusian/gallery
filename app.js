(async function () {
  const $ = (id) => document.getElementById(id);
  const data = await (await fetch("manifest.json")).json();
  const cats = data.categories, items = data.items;
  let current = "all", shown = [], open = -1;

  const filters = $("filters"), grid = $("grid");
  const mk = (id, label, n) => {
    const b = document.createElement("button");
    b.type = "button"; b.dataset.id = id; b.setAttribute("aria-pressed", "false");
    b.innerHTML = label + "<sup>" + n + "</sup>";
    b.onclick = () => setCategory(id);
    filters.appendChild(b);
  };
  mk("all", "All", items.length);
  cats.forEach((c) => mk(c.id, c.title, c.count));
  $("total").textContent = items.length + " images";

  function setCategory(id, push = true) {
    current = id;
    filters.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.id === id));
    const c = cats.find((x) => x.id === id);
    $("blurb").textContent = c ? c.description : "";
    shown = id === "all" ? items : items.filter((i) => i.category === id);
    grid.replaceChildren(...shown.map(tile));
    $("empty").hidden = shown.length > 0;
    if (push) history.replaceState(null, "", id === "all" ? location.pathname : "?c=" + id);
  }

  function tile(it, i) {
    const a = document.createElement("a");
    const ar = it.w / it.h;
    a.className = "tile"; a.href = "#" + it.id;
    a.style.setProperty("--a", ar.toFixed(4));
    a.style.setProperty("--g", Math.round(ar * 100));
    a.onclick = (e) => { e.preventDefault(); show(i); };
    const img = new Image();
    img.src = it.thumb; img.alt = it.title; img.loading = "lazy"; img.decoding = "async";
    img.width = it.w; img.height = it.h;
    img.onload = () => img.classList.add("in");
    if (img.complete) img.classList.add("in");
    const cap = document.createElement("div");
    cap.className = "cap";
    cap.innerHTML = "<span></span><span>" + it.w + "&times;" + it.h + "</span>";
    cap.firstChild.textContent = it.title;
    a.append(img, cap);
    return a;
  }

  const lb = $("lb"), lbImg = $("lb-img");
  let lastFocus = null;
  function show(i, push = true) {
    if (i < 0 || i >= shown.length) return;
    const it = shown[i];
    if (open < 0) lastFocus = document.activeElement;
    open = i;
    lb.hidden = false; document.body.style.overflow = "hidden";
    renderVariant(it, 0);
    [shown[i + 1], shown[i - 1]].forEach((n) => { if (n) new Image().src = n.view; });
    if (push) history.replaceState(null, "", location.pathname + (current === "all" ? "" : "?c=" + current) + "#" + it.id);
    $("lb-close").focus();
  }
  function renderVariant(it, vi) {
    const v = it.variants ? it.variants[vi] : it;
    lbImg.src = v.view; lbImg.alt = it.title;
    $("lb-title").textContent = it.title;
    $("lb-meta").textContent = v.w + " \u00d7 " + v.h;
    const vs = $("lb-vers"); vs.replaceChildren();
    if (it.variants) it.variants.forEach((x, k) => {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = x.label; b.setAttribute("aria-pressed", k === vi);
      b.onclick = () => renderVariant(it, k);
      vs.appendChild(b);
    });
    const dl = $("lb-dl"); dl.replaceChildren();
    v.files.forEach((f) => {
      const a = document.createElement("a");
      a.href = f.path; a.download = f.path.split("/").pop();
      a.textContent = f.ext.toUpperCase() + " " + f.w + "\u00d7" + f.h;
      const s = document.createElement("span"); s.textContent = f.size; a.appendChild(s);
      dl.appendChild(a);
    });
  }
  function close() {
    if (open < 0) return;
    open = -1; lb.hidden = true; document.body.style.overflow = "";
    lbImg.removeAttribute("src");
    history.replaceState(null, "", location.pathname + (current === "all" ? "" : "?c=" + current));
    if (lastFocus) lastFocus.focus();
  }
  const step = (d) => show((open + d + shown.length) % shown.length);
  $("lb-close").onclick = close;
  $("lb-prev").onclick = () => step(-1);
  $("lb-next").onclick = () => step(1);
  lb.addEventListener("click", (e) => { if (e.target.id === "lb-stage" || e.target === lb) close(); });
  document.addEventListener("keydown", (e) => {
    if (open < 0) return;
    if (e.key === "Escape") close();
    else if (e.key === "ArrowLeft") step(-1);
    else if (e.key === "ArrowRight") step(1);
  });
  let sx = null;
  lb.addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener("touchend", (e) => {
    if (sx === null) return;
    const dx = e.changedTouches[0].clientX - sx; sx = null;
    if (Math.abs(dx) > 60) step(dx < 0 ? 1 : -1);
  });

  const qc = new URLSearchParams(location.search).get("c");
  setCategory(cats.some((c) => c.id === qc) ? qc : "all", false);
  const hid = location.hash.slice(1);
  if (hid) {
    let i = shown.findIndex((x) => x.id === hid);
    if (i < 0) { setCategory("all", false); i = shown.findIndex((x) => x.id === hid); }
    if (i >= 0) show(i, false);
  }
})();
