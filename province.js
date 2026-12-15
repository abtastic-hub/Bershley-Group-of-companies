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
  const today = new Date(); today.setHours(0,0,0,0);
  const inProvince = v => (window.provinceOf ? window.provinceOf(v) === PROVINCE : (v.area || "").includes(PROVINCE));
  const active = vacancies.filter(v => inProvince(v) && (!v.closing || new Date(v.closing + "T23:59:59") >= today));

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
      ${v.email
        ? `<a class="btn btn-wa" href="mailto:${v.email}?subject=${encodeURIComponent("Application: " + v.title)}">&#9993; Apply by email</a>`
        : `<a class="btn btn-wa" target="_blank" rel="noopener" href="${waLink(`Hi, I'd like to apply for the "${v.title}" post at ${v.school || v.area}. This post is not applied online. Please send me the application details.`)}"><svg class="wa-icon"><use href="#wa"/></svg>Apply via WhatsApp</a>`}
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
  // Keep the headline count honest as posts expire/arrive
  var h1 = document.querySelector("section h1");
  if (h1 && active.length) h1.innerHTML = h1.innerHTML.replace(/\d+[+]?/, String(active.length));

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
      <div class="modal-actions">
        ${v.email
          ? `<a class="btn btn-wa" href="mailto:${v.email}?subject=${encodeURIComponent("Application: " + v.title)}">&#9993; Apply by email</a>`
          : `<a class="btn btn-wa" target="_blank" rel="noopener" href="${waLink(`Hi, I'd like to apply for the "${v.title}" post at ${v.school || v.area}. Please send me the application details.`)}"><svg class="wa-icon"><use href="#wa"/></svg>Apply via WhatsApp</a>`}
        ${v.url ? `<a class="btn btn-outline" href="${v.url}" target="_blank" rel="noopener">Original listing &#8597;</a>` : ""}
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
