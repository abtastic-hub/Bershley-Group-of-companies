// ====== EA VACANCIES (Education Assistant) ======
// Active education-assistant listings checked 21 Dec 2026. Expired or unconfirmed
// BEEI campaigns and stale job-board records are excluded.
// The 6-hourly updater refreshes entries that have an adzuna/jooble url once the
// Adzuna API key is configured; entries WITHOUT such a url are manual and never touched.
// Add your own with the same fields; "url", "closing" and "salary" are optional.
const eaVacancies = [
  { title:"Learning Assistant: Maths Lab — Nomzamo High School", employer:"Huddle Education", area:"Strand, Western Cape", subject:"Maths learning support", type:"Fixed-term", closing:"2027-01-06", url:"https://za.indeed.com/Teaching-Assistant-jobs-in-western-cape", salary:"R6,340 per month", overview:"Two learning assistants will support learners in the school's maths lab, help explain maths concepts in isiXhosa or English, assist with adaptive learning software and maintain a focused, supportive lab environment. Contract runs 13 January to 31 October 2027.", docs:"Matric with Mathematics (not Mathematical Literacy); able to explain maths in isiXhosa and English; computer confidence; patience and reliability.", instr:"Apply through the listing before 6 January 2027. Selection bootcamp is 12 January by invitation.", contact:"", posts:"2" },
  { title:"Learning Assistant: Maths Lab — Blackheath Sekondêr", employer:"Huddle Education", area:"Blackheath, Western Cape", subject:"Maths learning support", type:"Fixed-term", closing:"2027-01-06", url:"https://za.indeed.com/q-learning-support-assistant-l-cape-town-western-cape-jobs.html", salary:"R6,340 per month", overview:"Two learning assistants will support learners in the school's maths lab, help explain maths concepts in Afrikaans or English, assist with adaptive learning software and maintain a focused, supportive lab environment. Contract runs 13 January to 31 October 2027.", docs:"Matric with Mathematics (not Mathematical Literacy); able to explain maths in Afrikaans and English; computer confidence; patience and reliability.", instr:"Apply through the listing before 6 January 2027. Selection bootcamp is 11 January by invitation.", contact:"", posts:"2" },
  { title:"Teacher Assistant (FTC) — Languages — 2027 Talent Pool", employer:"SPARK Schools", area:"Multiple SPARK campuses, South Africa", subject:"Language classroom support", type:"Fixed-term (1 year)", closing:"", url:"https://za.linkedin.com/jobs/view/talent-pool-teacher-assistant-ftc-languages-2027-at-spark-schools-4498295901", salary:"Market related", overview:"SPARK Schools is recruiting for a 2027 teacher assistant talent pool across its campuses. Duties include classroom routines, small-group supervision, lesson preparation, marking support, learner progress monitoring and facilitating curriculum activities.", docs:"Fluent English; Matric plus NQF Level 4/5 and currently working toward a B.Ed (Senior/FET Languages); clear criminal record.", instr:"Apply through SPARK Schools' linked recruitment listing. Confirm campus availability and current status with the employer.", contact:"", posts:"Multiple campus pool" },
  { title:"Aftercare Assistant x2 (2027)", employer:"Maragon Olympus Preparatory School", area:"Pretoria, Gauteng", subject:"Homework and learner support", type:"Permanent", closing:"2027-01-08", url:"https://olympusprimary.simplify.hr/Vacancy/214924", salary:"", overview:"Support the aftercare manager with learner supervision, homework guidance, educational activities, routines, positive behaviour and learner safety. The advert is for two assistant positions.", docs:"Matric; previous experience supervising primary school children; child-protection screening and police clearance required.", instr:"Apply through the official ADvTECH careers listing by 8 January 2027.", contact:"", posts:"2" },
  { title:"Pre-Primary Classroom Assistant", employer:"Maragon Olympus Pre-Primary", area:"Pretoria, Gauteng", subject:"ECD classroom support", type:"Permanent", closing:"", url:"https://olympuspre-primary.simplify.hr/Vacancy/209655", salary:"", overview:"Assist the preschool teacher with daily learning activities, classroom routines, learner supervision and care. Support play-based learning, early literacy and numeracy, and inclusive participation.", docs:"Entry-level role; follow the employer's official listing for qualification and screening requirements.", instr:"Apply via the official ADvTECH careers listing. No closing date is published.", contact:"", posts:"" },
  { title:"Classroom Assistant — Glenvista Pre-Primary", employer:"Trinityhouse", area:"Johannesburg South, Gauteng", subject:"Pre-primary classroom support", type:"Permanent", closing:"", url:"https://trinityhouse.simplify.hr/Vacancy/215166", salary:"", overview:"Support classroom routines and school readiness, assist with learning activities and child development, and work with the school team to provide a positive learning environment for young children.", docs:"Matric; experience working with young children in a similar setting; strong communication and teamwork skills.", instr:"Apply through the official ADvTECH careers listing. No closing date is published.", contact:"", posts:"" },
  { title:"Aftercare Assistant — Lonehill Preparatory", employer:"Crawford International", area:"Johannesburg, Gauteng", subject:"Homework and aftercare support", type:"Permanent", closing:"", url:"https://crawford.simplify.hr/Vacancy/215050", salary:"", overview:"Supervise learners during lunch and aftercare, help with activities and provide homework support.", docs:"Matric or equivalent; at least three years of experience in a similar role; good communication and ability to relate well to young children.", instr:"Apply through the official ADvTECH careers listing. No closing date is published.", contact:"", posts:"" },
  { title:"Aftercare Assistant — Senior Prep (Grades 4–6)", employer:"Elkanah House", area:"Cape Town, Western Cape", subject:"Homework and aftercare support", type:"Contract", closing:"2026-12-22", url:"https://elkanahhouse.simplify.hr/Vacancy/214298", salary:"", overview:"Assist with aftercare supervision and activities, including homework support for Senior Prep learners.", docs:"Matric or equivalent; at least three years of experience in a similar role; good communication and ability to relate well to children.", instr:"Apply through the official ADvTECH careers listing by 22 December 2026.", contact:"", posts:"" },
  { title:"2027 Aftercare Assistant — Paulshof Primary", employer:"Nova Pioneer", area:"Paulshof, Johannesburg, Gauteng", subject:"Aftercare and learner support", type:"Full-time", closing:"", url:"https://za.indeed.com/School-Assistant-jobs-in-Tembisa%2C-Gauteng-1693", salary:"", overview:"Support the after-school programme for Grades 000–4 during term time and school holidays. Responsibilities include learner safety and supervision, running age-appropriate activities, managing behaviour and supporting dismissal procedures.", docs:"ECD certificate or current education studies advantageous; SACE; English proficiency; experience and interest in working with children.", instr:"Apply online. Nova Pioneer says applications are reviewed on an ongoing basis until a suitable candidate is identified.", contact:"", posts:"" },
  { title:"Preschool Teaching Assistant", employer:"Rose Cottage Independent Preschool", area:"Bergvliet, Cape Town, Western Cape", subject:"ECD / inclusive classroom support", type:"Temp to perm", closing:"", url:"https://za.indeed.com/q-teaching-assistant-l-cape-town%2C-western-cape-jobs.html", salary:"", overview:"Support teachers with daily classroom routines and age-appropriate activities, including children with diverse learning and developmental needs. The advertised start date is 1 January 2027.", docs:"Previous teaching assistant experience and experience supporting children with special needs required; ECD qualification advantageous.", instr:"Apply via Indeed and confirm the vacancy remains open with the preschool because no closing date is published.", contact:"", posts:"" }
];

// ====== EXPIRY + RENDER ======
(function(){
  // WhatsApp number (site.js already defines WA for static page elements; EA cards are
  // rendered after site.js runs, so we build the wa.me links ourselves right here)
  const list = document.getElementById("eaList");
  const today = new Date();
  const todayStr = today.getFullYear() + "-" + String(today.getMonth()+1).padStart(2,"0") + "-" + String(today.getDate()).padStart(2,"0");
  const active = eaVacancies.filter(v => !v.closing || (v.closing + "T23:59:59") >= todayStr);
  const areaSel = document.getElementById("eaArea");
  [...new Set(active.map(v => v.area))].sort().forEach(a => areaSel.add(new Option(a, a)));
  const typeSel = document.getElementById("eaType");
  [...new Set(active.map(v => v.type).filter(Boolean))].sort().forEach(t => typeSel.add(new Option(t, t)));

  function fmt(d){ return new Date(d).toLocaleDateString("en-ZA",{day:"numeric",month:"short",year:"numeric"}); }

  function render(){
    const q = document.getElementById("eaSearch").value.toLowerCase();
    const ar = areaSel.value;
    const ty = typeSel.value;
    const items = active.filter(v =>
      (!ar || v.area === ar) &&
      (!ty || v.type === ty) &&
      (!q || `${v.title} ${v.employer} ${v.area} ${v.subject}`.toLowerCase().includes(q))
    );
    list.innerHTML = items.map(v => `
      <div class="card vac">
        <div class="vac-top"><h3>${v.title}</h3></div>
        <p class="muted tech">${v.employer} · ${v.area}</p>
        <div class="vac-meta">${v.subject ? `<span class="tag">${v.subject}</span>` : ""}<span class="tag">${v.type || "Type not stated"}</span>${v.salary ? `<span class="tag">${v.salary}</span>` : ""}${v.url ? `<button class="tag tag-btn" data-id="${v.url}" type="button">Full post &#8599;</button>` : ""}</div>
        <div class="vac-actions" style="display:flex;gap:10px;margin-top:14px;flex-wrap:wrap">
          <span class="closing tech">${v.closing ? `Closes: ${fmt(v.closing)}` : "Closing date not stated"}</span>
        </div>
      </div>`).join("") || "";
    document.getElementById("noResults").textContent = items.length ? "" :
      "No EA posts match right now — new posts load automatically every 6 hours. Try clearing the filters.";
  }
  document.getElementById("eaSearch").addEventListener("input", render);
  areaSel.addEventListener("change", render);
  typeSel.addEventListener("change", render);
  list.addEventListener("click", e => {
    const b = e.target.closest("[data-id]");
    if (b) {
      const v = active.find(x => x.url === b.dataset.id);
      if (v) openPost(v);
    }
  });
  render();

  // ====== FULL POST MODAL ======
  const modal = document.getElementById("eaModal");
  function nl2br(s){ return (s || "").replace(/\n/g, "<br>"); }
  function openPost(v){
    document.getElementById("eaModalBody").innerHTML = `
      <h3>${v.title}</h3>
      <p class="muted tech">${v.employer} · ${v.area}</p>
      <div class="vac-meta" style="margin:12px 0">
        ${v.subject ? `<span class="tag">${v.subject}</span>` : ""}
        <span class="tag">${v.type || "Type not stated"}</span>
        ${v.salary ? `<span class="tag">${v.salary}</span>` : ""}
      </div>
      <span class="closing">${v.closing ? `Closes: ${fmt(v.closing)}` : "Closing date not stated"}</span>
      <div style="margin-top:16px">
        ${v.overview ? `<h3 style="font-size:1rem">About the post</h3><p class="tech">${nl2br(v.overview)}</p>` : ""}
        ${v.docs ? `<h3 style="font-size:1rem">Requirements</h3><p class="tech">${nl2br(v.docs)}</p>` : ""}
        ${v.instr ? `<h3 style="font-size:1rem">How to apply</h3><p class="tech">${nl2br(v.instr)}</p>` : ""}
        ${v.contact ? `<h3 style="font-size:1rem">Contacts</h3><p class="tech">${nl2br(v.contact)}</p>` : ""}
      </div>
      </div>`;
    modal.hidden = false;
  }
  function closePost(){ modal.hidden = true; }
  document.getElementById("eaModalClose").addEventListener("click", closePost);
  modal.addEventListener("click", e => { if (e.target === modal) closePost(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !modal.hidden) closePost(); });
})();
