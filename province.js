// ====== PROVINCE LANDING PAGES ======
// Reads the global `vacancies` array from vacancies.js, filters to this page's
// province (set in window.BERSHLEY_PROVINCE by the page), and renders grouped cards.
(function(){
  const PROVINCE = window.BERSHLEY_PROVINCE || "";
  const list = document.getElementById("pvList");
  if (!list || typeof vacancies === "undefined") return;

  const WANUM = "27665558793";
  const waLink = t => `https://wa.me/${WANUM}?text=${encodeURIComponent(t)}`;
  const fmt = iso => { const d = new Date(iso + "T12:00:00"); return d.toLocaleDateString("en-ZA", {day:"numeric", month:"short", year:"numeric"}); };
  const today = window.bershleyVacancyDay();
  const inProvince = v => (window.provinceOf ? window.provinceOf(v) === PROVINCE : (v.area || "").includes(PROVINCE));
  const active = vacancies.filter(v => inProvince(v) && window.bershleyVacancyIsActive(v, today));

  // Filters
  const searchEl = document.getElementById("pvSearch");
  const phaseSel = document.getElementById("pvPhase");
  const typeSel = document.getElementById("pvType");
  [...new Set(active.map(v => v.phase).filter(Boolean))].sort().forEach(p => phaseSel.add(new Option(p, p)));
  [...new Set(active.map(v => v.type).filter(Boolean))].sort().forEach(t => typeSel.add(new Option(t, t)));

  function card(v){
    return `<div class="card vac">
      <div class="vac-top"><h3>${v.title}</h3></div>
      <p class="muted tech">${v.school || "School not stated"} · ${v.area}</p>
      <div class="vac-meta">${v.subject ? `<span class="tag">${v.subject}</span>` : ""}<span class="tag">${v.phase || "Phase not stated"}</span>${v.type ? `<span class="tag">${v.type}</span>` : ""}${v.email ? "" : `<span class="tag">&#127979; Hand delivery</span>`}${v.url ? `<button class="tag tag-btn" data-id="${v.url}" type="button">Full post &#8597;</button>` : ""}</div>
      <span class="closing">${v.closing ? `Closes: ${fmt(v.closing)}` : "Closing date not stated"}</span>
    </div>`;
  }

  function render(){
    const q = (searchEl.value || "").toLowerCase();
    const ph = phaseSel.value, ty = typeSel.value;
    const items = active.filter(v =>
      (!ph || v.phase === ph) && (!ty || v.type === ty) &&
      (!q || `${v.title} ${v.school || ""} ${v.area} ${v.subject || ""}`.toLowerCase().includes(q))
    );
    const PHASES = ["Foundation Phase","Intermediate Phase","Intermediate and Senior Phase","Senior Phase","FET Phase","Phase not stated"];
    const groups = {};
    items.forEach(v => { const k = PHASES.includes(v.phase) ? v.phase : "Phase not stated"; (groups[k] = groups[k] || []).push(v); });
    const order = PHASES.filter(p => groups[p]).concat(Object.keys(groups).filter(k => !PHASES.includes(k)));
    list.innerHTML = order.map(p => `
      <h3 class="vac-cat tech">${p} <span class="muted">(${groups[p].length})</span></h3>
      <div class="grid g3 vac-group">${groups[p].map(card).join("")}</div>`).join("");
    const nr = document.getElementById("noResults");
    if (items.length) { nr.style.display = "none"; }
    else { nr.style.display = "block"; nr.textContent = `No posts in ${PROVINCE} match right now — new posts land every 6 hours. Message us and we'll alert you.`; }
  }
  [searchEl, phaseSel, typeSel].forEach(el => el.addEventListener("input", render));
  render();
  // Live provincial count and search/share metadata; use exactly the rendered list.
  const n = active.length, post = n === 1 ? "post" : "posts";
  const total = document.getElementById("provinceTotal");
  const label = document.getElementById("provincePostLabel");
  if (total) total.textContent = n.toLocaleString("en-ZA");
  if (label) label.textContent = "live " + post;
  document.title = `Teaching Vacancies in ${PROVINCE} (${n} ${post}) — South Africa | Bershley Group`;
  const setMeta = (selector, content) => {
    const node = document.querySelector(selector);
    if (node) node.setAttribute("content", content);
  };
  setMeta('meta[property="og:title"]', `Teaching Vacancies in ${PROVINCE} (${n} ${post}) | Bershley Group`);
  const noun = n === 1 ? "teacher vacancy" : "teacher vacancies";
  setMeta('meta[name="description"]', `${n} ${noun} in ${PROVINCE}, South Africa, updated every 6 hours. View full post details and application instructions.`);
  setMeta('meta[property="og:description"]', `${n} ${noun} in ${PROVINCE}, updated every 6 hours. Full post details on-site.`);

  // Full-post modal
  const modal = document.getElementById("postModal");
  const nl2br = s => (s || "").replace(/\n/g, "<br>");
  const esc = s => (s || "");
  function openPost(v){
    document.getElementById("postModalBody").innerHTML = `
      <h3>${v.title}</h3>
      <p class="muted tech" style="margin-bottom:4px">${v.school || "School not stated"} · ${v.area}</p>
      <div class="vac-meta" style="margin:10px 0">${v.subject ? `<span class="tag">${v.subject}</span>` : ""}<span class="tag">${v.phase || "Phase not stated"}</span>${v.type ? `<span class="tag">${v.type}</span>` : ""}<span class="closing">${v.closing ? `Closes: ${fmt(v.closing)}` : "Closing date not stated"}</span></div>
      ${v.overview ? `<h4>Vacancy overview</h4><p>${esc(v.overview)}</p>` : ""}
      ${v.docs ? `<h4>Requirements</h4><p>${esc(v.docs)}</p>` : ""}
      ${v.instr ? `<h4>How to apply</h4><p>${esc(v.instr)}</p>` : ""}
      ${v.contact ? `<h4>School contact details</h4><p>${esc(v.contact)}</p>` : ""}
      ${v.posts ? `<h4>Number of posts</h4><p>${esc(v.posts)}</p>` : ""}
      </div>`;
    modal.hidden = false;
  }
  list.addEventListener("click", e => {
    const b = e.target.closest("button[data-id]");
    if (b) { const v = active.find(x => x.url === b.dataset.id); if (v) openPost(v); }
  });
  document.getElementById("postModalClose").addEventListener("click", () => modal.hidden = true);
  modal.addEventListener("click", e => { if (e.target === modal) modal.hidden = true; });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !modal.hidden) modal.hidden = true; });
})();
