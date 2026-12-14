// ====== EA VACANCIES (Education Assistant) ======
// 8 posts seeded 11 Dec 2026 (verified listings via Jooble and Adzuna).
// The 6-hourly updater refreshes entries that have an adzuna/jooble url once the
// Adzuna API key is configured; entries WITHOUT such a url are manual and never touched.
// Add your own with the same fields; "url", "closing" and "salary" are optional.
const eaVacancies = [
  { title:"Teacher Assistant (FTC) — SPARK Riversands High School", employer:"SPARK Schools", area:"Gauteng", subject:"Classroom support, Coding & Robotics", type:"Fixed-term", closing:"", url:"https://za.jooble.org/jdp/-7227993508637003657", salary:"", overview:"Assist lead teachers at SPARK Riversands High School with classroom routines, preparation, small group supervision and creating a conducive learning environment. Support lesson planning, teaching aids, assessments, marking, scholar progress monitoring and facilitate Coding and Robotics lessons as part of the SPARK curriculum.", docs:"Relevant qualification advantageous; love of learning and strong work ethic; clear criminal record.", instr:"Apply via the Jooble listing page.", contact:"", posts:"" },
  { title:"Assistant Teacher", employer:"AngelCare", area:"Johannesburg, Gauteng", subject:"ECD classroom support", type:"Full-time", closing:"", url:"https://za.jooble.org/jdp/-3649591189058882138", salary:"", overview:"Support the educational development of students in a classroom setting. Work closely with the lead teacher to implement lesson plans, provide instructional support and foster a positive learning environment.", docs:"Relevant ECD or teaching assistance qualification advantageous; patience and strong communication skills.", instr:"Apply via the Jooble listing page.", contact:"", posts:"" },
  { title:"Assistant Teacher (ECD, Montessori)", employer:"InspHired Recruitment", area:"Sea Point, Cape Town, Western Cape", subject:"ECD (ages 3-6)", type:"Full-time", closing:"", url:"https://www.adzuna.co.za/details/5250814293", salary:"R8 000 per month", overview:"Assistant Teacher needed at an ECD school in Sea Point, Cape Town. Handle children aged 3-6, assist with school communications (newsletter, website, Facebook, Instagram, WhatsApp), draft letters and emails, send termly invoices, write progress reports, keep records of Montessori presentations and handle parent enquiries.", docs:"Montessori 3-6 training; paediatric first aid (level 1); police clearance; computer literate; excellent verbal and written communication.", instr:"Apply via the Adzuna listing page.", contact:"", posts:"" },
  { title:"Teacher Assistant", employer:"Govnet", area:"Polokwane, Limpopo", subject:"Learning support material, learner records", type:"Temporary", closing:"", url:"https://za.jooble.org/jdp/2513999277774731474", salary:"", overview:"Develop and maintain learning and teaching support material, plan and prepare lessons with the team, maintain accurate learner records and attendance registers, assess learner performance and provide constructive feedback in line with the curriculum.", docs:"SACE registration where applicable; recognised teaching, training or relevant qualification; classroom or facilitation experience; strong organisational and communication skills.", instr:"Apply via the Jooble listing page.", contact:"", posts:"" },
  { title:"Special Needs Education Assistant", employer:"Placements24", area:"Gqeberha (Port Elizabeth), Eastern Cape", subject:"LSEN / inclusive education", type:"Full-time", closing:"", url:"https://za.jooble.org/jdp/-4821124908018988305", salary:"", overview:"Support students with diverse learning needs at an educational support centre in Port Elizabeth. Hybrid role: in-person classroom assistance plus remote preparation and follow-up. Implement individualised education plans (IEPs) with teachers and therapists, providing one-on-one and small-group academic and behavioural support.", docs:"Understanding of special educational needs; patient and adaptable; commitment to inclusive education.", instr:"Apply via the Jooble listing page.", contact:"", posts:"" },
  { title:"Special Needs Childminder and Educational Assistant", employer:"Placements24", area:"Nelspruit, Mpumalanga", subject:"LSEN (mild learning challenges)", type:"Part-time", closing:"", url:"https://za.jooble.org/jdp/-8302070821641301728", salary:"", overview:"Support a bright, energetic 6-year-old with mild learning challenges. One-on-one support, supervision and engaging educational activities. Work with parents and the child's school to reinforce learning, development and confidence.", docs:"Experience with special educational needs; warm, patient and dedicated approach.", instr:"Apply via the Jooble listing page.", contact:"", posts:"" },
  { title:"Special Needs Childcare Assistant & Educator", employer:"Placements24", area:"Kimberley, Northern Cape", subject:"LSEN / childcare", type:"Full-time", closing:"", url:"https://za.jooble.org/jdp/-3794214488252947491", salary:"", overview:"Pivotal role supporting children with special educational needs in Kimberley: classroom assistance, individual support and caring for the holistic development of each learner.", docs:"Experience with special needs childcare; compassionate and reliable.", instr:"Apply via the Jooble listing page.", contact:"", posts:"" },
  { title:"Grade R Teacher's Assistant & Aftercare Assistant", employer:"The Stork's Nest Grade R and Aftercare", area:"Somerset West, Western Cape", subject:"Grade R + aftercare", type:"Temporary", closing:"", url:"https://za.indeed.com/job/grade-r-teachers-assistant-and-aftercare-assistant-2e16cfb3833790aa", salary:"R200 – R250 a day", overview:"Help in the Grade R classroom in the mornings and supervise primary school children in the afternoons: homework help, play and activities. Willingness to assist with other duties when coworkers are absent.", docs:"Matric; experience with children (ECD training a bonus); energetic, patient and enthusiastic.", instr:"Send your CV and a short motivation via the Indeed listing.", contact:"", posts:"" },
  { title:"YES Candidate: Primary School Assistant", employer:"Curro Protea Glen", area:"Soweto, Gauteng", subject:"Classroom support (YES programme)", type:"Part-time", closing:"", url:"https://za.indeed.com/viewjob?jk=1612bc3737838e1e", salary:"", overview:"Assist the teacher with daily classroom activities and lesson preparation, supervise learners during class, playtime and meal breaks, help with educational activities and personal care, prepare teaching materials and maintain a clean, safe learning environment. Commences August 2026.", docs:"SA youth aged 18-34; previously unemployed; qualification towards B.Ed Intermediate.", instr:"Apply online via the Curro Recruitment Portal (see the Indeed listing).", contact:"", posts:"" },
  { title:"Foundation Phase Teacher Assistant (1-year contract)", employer:"Clifton School", area:"Morningside, Durban, KwaZulu-Natal", subject:"Foundation Phase (boys' school)", type:"Contract", closing:"", url:"https://www.isasa.org/vacancies/listing/foundation-phase-teacher-assistant-2/", salary:"", overview:"Clifton School, the independent boys' school in Morningside Durban, seeks a competent Teacher Assistant for the Foundation Phase on a one-year contract commencing Term 1 of 2027. Support classroom activities, routines and the overall learning environment, and help build trusting relationships with pupils, teachers and parents.", docs:"Previous TA experience advantageous but not essential; genuine love of teaching young children; calm, patient, caring attitude; strong communication and organisational skills.", instr:"Apply via the ISASA listing page.", contact:"", posts:"" },
  { title:"Grade R Classroom Assistant (SGB post)", employer:"Bay Primary School", area:"Fish Hoek, Cape Town, Western Cape", subject:"Grade R / pre-primary", type:"Full-time", closing:"", url:"https://oldschoolties.co.za/jobs/foundation-phase-junior-primary/grade-r-classroom-assistant-positionbpsctgr/", salary:"", overview:"Bay Primary School invites suitably qualified applicants for a Grade R Classroom Assistant in the Pre-Primary section, based in Fish Hoek, commencing January 2027. Assistants and learnership students benefit from ongoing training, practical experience and mentorship. This is a School Governing Body (SGB) post.", docs:"ECD qualification (NQF Level 4/5) or Grade R Diploma, or enrolled/planning to enrol in 2027; passion for working with young children; willingness to help with academic, sporting and cultural activities; police clearance.", instr:"Apply via the Old School Ties listing page.", contact:"", posts:"" },
  { title:"Education Assistant (BEEI) — watch SA Youth", employer:"Basic Education Employment Initiative", area:"South Africa (nationwide)", subject:"Curriculum, ICT e-Cadres, Reading Champions", type:"Contract (5-6 months)", closing:"", url:"", salary:"R4 000 per month stipend (previous phase)", overview:"The official government EA intake runs on SA Youth only (sayouth.mobi). When a phase opens, register or log in, complete your profile to 100% and search \"Education Assistant\" or \"General School Assistant\", then choose a school within 5 km (urban) or 30 km (rural). Typical criteria: SA ID, age 18-34 (LSEN schools 18-39), unemployed, not studying, police clearance, Matric for EA roles. Application windows are usually only 2-3 weeks.", docs:"SA ID (13-digit barcoded); Matric for EA roles; police clearance; proof of residence.", instr:"Register free at sayouth.mobi (zero-rated data) and watch the DBE BEEI page for the Phase VI announcement.", contact:"SA Youth hotline: 0800 72 72 72", posts:"" }
];

// ====== EXPIRY + RENDER ======
(function(){
  // WhatsApp number (site.js already defines WA for static page elements; EA cards are
  // rendered after site.js runs, so we build the wa.me links ourselves right here)
  const WANUM = "27665558793";
  const waApply = v => `https://wa.me/${WANUM}?text=${encodeURIComponent(`Hi! I'd like to apply for the ${v.title} post at ${v.employer}. Please help me get my CV delivered.`)}`;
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
          <a class="btn btn-wa" href="${waApply(v)}" target="_blank" rel="noopener">Apply via us</a>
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
      <div class="modal-actions">
        <a class="btn btn-wa" href="${waApply(v)}" target="_blank" rel="noopener">Apply via us (we deliver your CV)</a>
        ${v.url ? `<a class="btn btn-outline" href="${v.url}" target="_blank" rel="noopener">Apply on the listing &#8599;</a>` : ""}
      </div>`;
    modal.hidden = false;
  }
  function closePost(){ modal.hidden = true; }
  document.getElementById("eaModalClose").addEventListener("click", closePost);
  modal.addEventListener("click", e => { if (e.target === modal) closePost(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !modal.hidden) closePost(); });
})();
