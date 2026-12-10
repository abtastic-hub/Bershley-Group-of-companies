  // ====== VACANCIES ======
  // 73 posts sourced from edupstairs.org/teaching-posts on 10 Dec 2026.
  // Expired posts (past closing date) are hidden automatically below.
  // Add your own with the same fields; "url" and "closing" are optional.
  const vacancies = [
    { title:"All subjects (Grade 4-6)", school:"Heatherdale Primary School", area:"Western Cape", phase:"Intermediate Phase", type:"Temporary", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65437/" },
    { title:"English FAL and Social Sciences (Grade 4-7)", school:"Dzamba Primary School", area:"Limpopo", phase:"Intermediate and Senior Phase", type:"Temporary", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65410/" },
    { title:"Post 1 Afrikaans FAL (Grade 7-9) Post 2 Mathematics (Grade 8-12) Post 3 Tourism (Grade 10-12) Post 4 Geography (Grade 10-12)", school:"Lighthouse Christian College Brits", area:"North West", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65388/" },
    { title:"Geography (Grade 10-12)", school:"Hamptons High", area:"KwaZulu-Natal", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65330/" },
    { title:"Mathematical Literacy (Grade 10-12)", school:"Hamptons High", area:"KwaZulu-Natal", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65329/" },
    { title:"Mathematics, English and Life Skills (Grade R)", school:"Windmill Park Primary School", area:"Gauteng", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65323/" },
    { title:"Social Sciences and History (Grade 8-12)", school:"Boksburg High School", area:"Gauteng", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65316/" },
    { title:"Mathematical Literacy (Grade 10-12)", school:"Sunward Park High School", area:"Gauteng", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65314/" },
    { title:"Afrikaans (Grade 10-12)", school:"Hamptons High", area:"KwaZulu-Natal", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65265/" },
    { title:"Mathematics (Grade 10-12)", school:"Hamptons High", area:"KwaZulu-Natal", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65264/" },
    { title:"Physical Science (Grade 10-12)", school:"Hamptons High", area:"KwaZulu-Natal", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65263/" },
    { title:"Afrikaans FAL, English HL, Mathematics and Life Skills (Grade 3)", school:"Groblersdal Academy", area:"Limpopo", phase:"Foundation Phase", type:"", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65041/" },
    { title:"Economics, Accounting and Business Studies (Grade 10-12) EMS (Grade 8-9)", school:"Groblersdal Academy", area:"Limpopo", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65039/" },
    { title:"Life Sciences (Grade 10-12) Technology (Grade 8-9) Robotics (Grade 8)", school:"Groblersdal Academy", area:"Limpopo", phase:"FET Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/65034/" },
    { title:"English, Mathematics, Natural Sciences and Technology (Grade 4-7)", school:"Cresca Primary School", area:"Western Cape", phase:"Intermediate and Senior Phase", type:"Permanent", closing:"2026-12-10", url:"https://www.edupstairs.org/teaching-posts/64931/" },
    { title:"Mathematics (Grade 6-7) Natural Sciences (Grade 4) English (Grade 4-6) Life Orientation (Grade 7)", school:"Mahlwareng Primary School", area:"Limpopo", phase:"Intermediate and Senior Phase", type:"Temporary", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65493/" },
    { title:"English and Sepedi (Grade 4-7) EMS (Grade 7)", school:"Mahlwareng Primary School", area:"Limpopo", phase:"Intermediate and Senior Phase", type:"Temporary", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65491/" },
    { title:"Post 1 History and English (Grade 8-12) Post 2 Mathematics and Physical Sciences (Grade 8-12) Post 3 English and Life Orientation (Grade 8-12) Post 4-Secondment…", school:"Masibambisane High School", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65487/" },
    { title:"Mathematics and IsiXhosa (Grade 4-7)", school:"Bongolethu Public Primary School", area:"Western Cape", phase:"Intermediate and Senior Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65485/" },
    { title:"Post 1 Afrikaans and English (Grade R-3) Post 2-Intersen Phase Afrikaans FAL (Grade 4-7) Post 3-Intersen Phase Natural Sciences and Technology (Grade 4-6) Post 4-Senior/…", school:"Orel Private Academy", area:"Northern Cape", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65475/" },
    { title:"English HL (Grade 8-12)", school:"Carlerton Jones High School", area:"Gauteng", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65435/" },
    { title:"English FAL (Grade 10-12)", school:"Gobetsen Secondary School", area:"Limpopo", phase:"FET Phase", type:"Substitute Post", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65431/" },
    { title:"Mathematics (Grade 6-7) Natural Sciences and Technology (Grade-6)", school:"Mashiyane Primary School", area:"Limpopo", phase:"Intermediate and Senior Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65424/" },
    { title:"Post 1 English HL, Afrikaans FAL, Mathematics and Life Skills (Grade 1) Post 2 English HL, Afrikaans FAL, Mathematics and Life Skills (Grade 3)", school:"Kruitberg Primary School", area:"Free State", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65407/" },
    { title:"All subjects (Grade R-3)", school:"Berseba Primary School", area:"North West", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65406/" },
    { title:"Mathematics, Natural Sciences and Technology (Grade 4-6)", school:"Berseba Primary School", area:"North West", phase:"Intermediate Phase", type:"Substitute Post", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65403/" },
    { title:"Siswati, English, Mathematics and Life Skills (Grade R-3)", school:"Buhle Primary School", area:"Mpumalanga", phase:"Foundation Phase", type:"Temporary", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65384/" },
    { title:"Afrikaans (Grade 10-12)", school:"New Horizon College", area:"Free State", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65338/" },
    { title:"Mathematics (Grade 8-12)", school:"Generation Schools", area:"Gauteng", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65266/" },
    { title:"Grade R teacher", school:"Cresco Preschool", area:"Gauteng", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65252/" },
    { title:"Post 1 Mathematics, English HL, Life Skills and Afrikaans (Grade 1) Post 2-Intermediate and Senior Phase Mathematics and Social Sciences (Grade 4) Social Sciences (Grade…", school:"Living Water Christian School", area:"North West", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65210/" },
    { title:"Post 1 Grade R Teacher Post 2 Grade 1 Teacher", school:"Al Huda Muslim School", area:"North West", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65166/" },
    { title:"Engineering Graphics and Design and Technology (Grade 10-12)", school:"Rising Stars Academy", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65091/" },
    { title:"Mathematics (Grade 9-11)", school:"Apex High School", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65087/" },
    { title:"Business Studies (Grades 10–12)", school:"Apex High School in Eerste River", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/65031/" },
    { title:"Life Science and Natural Sciences (Grade 8-12)", school:"Khulani High School", area:"Western Cape", phase:"FET Phase", type:"Temporary", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/64966/" },
    { title:"Post 1 IsiXhosa HL (Grade 10-12) Post 2 History (Afrikaans)(Grade 10-12) Post 3 Mathematics (Afrikaans)(Grade 8-9) Post 4 Mathematical Literacy (English)(Grade 10-12)", school:"Jeffreys Bay Comprehensive High School", area:"Eastern Cape", phase:"FET Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/64926/" },
    { title:"Mathematics, Natural Sciences, Technology, Languages and Social Sciences (Grade 4-6)", school:"EASTC Technical School", area:"Limpopo", phase:"Intermediate Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/64901/" },
    { title:"All subjects (Grade R-3)", school:"EASTC Technical School", area:"Limpopo", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-11", url:"https://www.edupstairs.org/teaching-posts/64899/" },
    { title:"Afrikaans FAL (Grade 4-7)", school:"Llandudno Primary School", area:"Western Cape", phase:"Intermediate and Senior Phase", type:"Permanent", closing:"2026-12-13", url:"https://www.edupstairs.org/teaching-posts/65415/" },
    { title:"All subjects (Grade R)", school:"Botlehadi Primary School", area:"Free State", phase:"Foundation Phase", type:"Permanent", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65457/" },
    { title:"English (Grade 4-6) Social Sciences (Grade 5) Natural Sciences and Technology (Grade 4)", school:"St Marks Community School", area:"Eastern Cape", phase:"Intermediate Phase", type:"Permanent", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65380/" },
    { title:"Sesotho, English and Social Sciences (Grade 4-6)", school:"WD Oliphant Primary School", area:"Gauteng", phase:"Intermediate Phase", type:"Permanent", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65310/" },
    { title:"Mathematics (Grade 9-11) Physical Sciences (Grade 10-11)", school:"The Ark Christian School", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65260/" },
    { title:"Mathematics (Grade 4-7)", school:"The Ark Christian School", area:"Western Cape", phase:"Intermediate and Senior Phase", type:"Permanent", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65259/" },
    { title:"EMS (Grade 7-9) Business Studies and Life Orientation (Grade 10-12)", school:"The Ark Christian School", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65257/" },
    { title:"English HL and Afrikaans FAL (Grade R-3)", school:"Platinum Village Primary", area:"North West", phase:"Foundation Phase", type:"Temporary", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65192/" },
    { title:"Sesotho, English and Social Sciences (Grade 4-6)", school:"WD Oliphant Primary School", area:"Gauteng", phase:"Intermediate Phase", type:"Permanent", closing:"2026-12-14", url:"https://www.edupstairs.org/teaching-posts/65164/" },
    { title:"English HL (Grade 8-10)", school:"Levubu High School", area:"Limpopo", phase:"FET Phase", type:"Temporary", closing:"2026-12-15", url:"https://www.edupstairs.org/teaching-posts/65438/" },
    { title:"Accounting (Grade 10-12) EMS (Grade 8-9)", school:"Daliwonga Secondary School", area:"Gauteng", phase:"FET Phase", type:"Permanent", closing:"2026-12-15", url:"https://www.edupstairs.org/teaching-posts/65399/" },
    { title:"Geography (Grade 10-12) Social Sciences (Grade 8-9)", school:"St Anne&#039;s Secondary School", area:"North West", phase:"FET Phase", type:"Temporary", closing:"2026-12-15", url:"https://www.edupstairs.org/teaching-posts/65302/" },
    { title:"IsiZulu and Geography (Grade 8-9)", school:"Pinnacle College", area:"Gauteng", phase:"FET Phase", type:"Permanent", closing:"2026-12-15", url:"https://www.edupstairs.org/teaching-posts/65209/" },
    { title:"Senior Phase Teacher (Grade 8-9)", school:"Willow Tree Academy", area:"North West", phase:"FET Phase", type:"Permanent", closing:"2026-12-15", url:"https://www.edupstairs.org/teaching-posts/64493/" },
    { title:"All subjects (Grade 4)", school:"Kammaland College", area:"KwaZulu-Natal", phase:"Intermediate Phase", type:"Permanent", closing:"2026-12-16", url:"https://www.edupstairs.org/teaching-posts/65393/" },
    { title:"Post 1 IsiZulu FAL (Grade 8-9) Post 2 IsiZulu FAL (Grade 10-12) Post 3 Afrikaans FAL (Grade 8-12) Post 4 History (Grade 8-12) Post 5…", school:"Hillview Secondary School", area:"KwaZulu-Natal", phase:"FET Phase", type:"Permanent", closing:"2026-12-18", url:"https://www.edupstairs.org/teaching-posts/65453/" },
    { title:"Mathematics and Physical Sciences (Grade 10-12)", school:"Mojagedi Secondary School", area:"North West", phase:"FET Phase", type:"Temporary", closing:"2026-12-20", url:"https://www.edupstairs.org/teaching-posts/65422/" },
    { title:"Post 1 English FAL and Life Orientation (Grade 10-12) Post 2 Engineering Graphics and Design, Mechanical Technology (Grade 10-12) Post 3-Substitute Geography and Life Orientation…", school:"Rorobhani Secondary School", area:"Mpumalanga", phase:"FET Phase", type:"Permanent", closing:"2026-12-31", url:"https://www.edupstairs.org/teaching-posts/65458/" },
    { title:"Post 1- Student Teacher Foundation Phase Post 2- Student Teacher Intermediate and Senior Phase", school:"Kommetjie Primary School", area:"Western Cape", phase:"Foundation Phase", type:"Permanent", closing:"2027-01-03", url:"https://www.edupstairs.org/teaching-posts/65418/" },
    { title:"Music Teacher (Piano)", school:"Rustenburg Girls’ Junior School", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2027-01-04", url:"https://www.edupstairs.org/teaching-posts/65473/" },
    { title:"Post 1 Mathematics (Grade 8-12) Post 2 Economics and Business Studies (Grade 10-12)", school:"Welkom-Gimnasium", area:"Free State", phase:"FET Phase", type:"Permanent", closing:"2027-01-04", url:"https://www.edupstairs.org/teaching-posts/65428/" },
    { title:"Post 1 Economics and Management Sciences (Grade 8-9) Post 2 Physical Sciences (Grade 10-12) Post 3 Afrikaans (Grade 9-10) Post 4 Mathematics (Grade 8-9) Post…", school:"Al-Azhar Institute of Cape Town", area:"Western Cape", phase:"FET Phase", type:"Permanent", closing:"2027-01-04", url:"https://www.edupstairs.org/teaching-posts/65174/" },
    { title:"Intermediate or Senior Phase Teacher", school:"Rustenburg Girls’ Junior School", area:"Western Cape", phase:"Intermediate and Senior Phase", type:"Permanent", closing:"2027-01-05", url:"https://www.edupstairs.org/teaching-posts/65466/" },
    { title:"Mathematics (Grade 8-12) Natural Sciences (Grade 8-9) Life Sciences (Grade 10-12)", school:"Richem Secondary School", area:"KwaZulu-Natal", phase:"FET Phase", type:"Permanent", closing:"2027-01-06", url:"https://www.edupstairs.org/teaching-posts/65395/" },
    { title:"Post 11 Sepedi HL, English FAL and Mathematics (Grade 4-6) Post 12 English FAL, Mathematics and Life Skills/ Life Orientation (Grade 4-6)", school:"Sedibeng Special School", area:"Limpopo", phase:"Intermediate Phase", type:"Permanent", closing:"2027-01-08", url:"https://www.edupstairs.org/teaching-posts/65432/" },
    { title:"Geography (Grade 8-11)", school:"Claremont High School", area:"Western Cape", phase:"FET Phase", type:"Substitute Post", closing:"2027-01-09", url:"https://www.edupstairs.org/teaching-posts/64956/" },
    { title:"English FAL and Mathematics (Grade 8-12)", school:"Magale Secondary School", area:"Limpopo", phase:"FET Phase", type:"Substitute Post", closing:"2027-01-11", url:"https://www.edupstairs.org/teaching-posts/65483/" },
    { title:"Food Production (LSEN)", school:"Gen Piet Joubert School", area:"Limpopo", phase:"Intermediate Phase", type:"Temporary", closing:"2027-01-11", url:"https://www.edupstairs.org/teaching-posts/65020/" },
    { title:"Mathematics and Information Communication Technology", school:"Gen Piet Joubert School", area:"Limpopo", phase:"Intermediate Phase", type:"Temporary", closing:"2027-01-11", url:"https://www.edupstairs.org/teaching-posts/65018/" },
    { title:"Mathematics (Grade 6-7) English FAL (Grade 6) Creative Arts (Grade 7)", school:"Matiki Mooketsi Primary School", area:"North West", phase:"Intermediate and Senior Phase", type:"Substitute Post", closing:"2027-01-13", url:"https://www.edupstairs.org/teaching-posts/65464/" },
    { title:"English FAL and Life Orientation (Grade 8-12)", school:"Gerson-Ntjie Secondary School", area:"Limpopo", phase:"FET Phase", type:"Temporary", closing:"2027-01-13", url:"https://www.edupstairs.org/teaching-posts/65179/" },
    { title:"History (Grade 10-12)", school:"Makgwahleng Secondary School", area:"Limpopo", phase:"FET Phase", type:"Permanent", closing:"2027-01-14", url:"https://www.edupstairs.org/teaching-posts/65177/" },
    { title:"Post 22 Sepedi, Mathematics, English FAL and Life Skills (Grade R-3) Post 23 Sepedi, Mathematics, English FAL and Life Skills (Grade R-3)", school:"Jacob Langa Primary School", area:"Limpopo", phase:"Foundation Phase", type:"Permanent", closing:"2027-01-15", url:"https://www.edupstairs.org/teaching-posts/65480/" },
    { title:"History and Geography Grade 10-12", school:"Nm Tsuene High School", area:"Gauteng", phase:"FET Phase", type:"Permanent", closing:"2027-05-27", url:"https://www.edupstairs.org/teaching-posts/47805/" },
  ];

// ====== RENDERING (only runs on the vacancies page) ======
(function(){
  const list = document.getElementById("vacList");
  if (!list) return;

  // Auto-hide expired vacancies (keeps them visible up to and including their closing date)
  const today = new Date(); today.setHours(0,0,0,0);
  const activeVacancies = vacancies.filter(v => !v.closing || new Date(v.closing + "T23:59:59") >= today);

  const areaSel = document.getElementById("area");
  [...new Set(activeVacancies.map(v => v.area))].sort().forEach(a => areaSel.add(new Option(a, a)));

  function fmt(d){ return new Date(d).toLocaleDateString("en-ZA",{day:"numeric",month:"short",year:"numeric"}); }

  function render(){
    const q = document.getElementById("search").value.toLowerCase();
    const ph = document.getElementById("phase").value;
    const ar = areaSel.value;
    const items = activeVacancies.filter(v =>
      (!ph || v.phase === ph) && (!ar || v.area === ar) &&
      (!q || `${v.title} ${v.school} ${v.area}`.toLowerCase().includes(q))
    );
    list.innerHTML = items.map(v => `
      <div class="card vac">
        <div class="vac-top"><h3>${v.title}</h3></div>
        <p class="muted tech">${v.school} · ${v.area}</p>
        <div class="vac-meta"><span class="tag">${v.phase || "Phase not stated"}</span>${v.type ? `<span class="tag">${v.type}</span>` : ""}${v.url ? `<a class="tag" href="${v.url}" target="_blank" rel="noopener">Full post \u2197</a>` : ""}</div>
        <span class="closing">${v.closing ? `Closes: ${fmt(v.closing)}` : "Closing date not stated"}</span>
        <a class="btn btn-wa" target="_blank" rel="noopener"
           href="${waLink(`Hi, I'd like to apply for the "${v.title}" post at ${v.school} (${v.area}). Please deliver my CV (R150 per CV).`)}">
           <svg class="wa-icon"><use href="#wa"/></svg>Apply via us</a>
      </div>`).join("");
    const nr = document.getElementById("noResults");
    if (items.length) { nr.style.display = "none"; }
    else { nr.style.display = "block"; nr.textContent = "No vacancies match your search. Message us for vacancy alerts."; }
  }
  ["search","phase","area"].forEach(id => document.getElementById(id).addEventListener("input", render));
  render();
})();
