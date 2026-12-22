/* Bershley vacancy helper. It reads the public listing data locally in the browser. */
(function(){
  if(document.getElementById("bh-launcher")) return;
  const style=document.createElement("link");style.rel="stylesheet";style.href="vacancy-helper.css?v=1";document.head.appendChild(style);

  const launcher=document.createElement("button");launcher.id="bh-launcher";launcher.type="button";launcher.setAttribute("aria-expanded","false");launcher.setAttribute("aria-controls","bh-panel");launcher.textContent="💬 Vacancy help";
  const panel=document.createElement("section");panel.id="bh-panel";panel.hidden=true;panel.setAttribute("aria-label","Bershley vacancy helper");panel.innerHTML=`<div class="bh-head"><div><strong>Bershley Vacancy Helper</strong><small>Search listings · application help</small></div><button class="bh-close" type="button" aria-label="Close chat">Close</button></div><div id="bh-messages" role="log" aria-live="polite"></div><div class="bh-suggestions"><button type="button">Jobs in Gauteng</button><button type="button">Show closing soon</button><button type="button">How do I apply?</button><button type="button">EA vacancies</button></div><div class="bh-note">Search runs in your browser. Confirm details with the employer.</div><form class="bh-compose"><input id="bh-input" autocomplete="off" aria-label="Ask about vacancies" placeholder="Ask about a role, area or application…"><button id="bh-send" type="submit">Send</button></form>`;
  document.body.append(launcher,panel);
  const messages=panel.querySelector("#bh-messages"),input=panel.querySelector("#bh-input"),form=panel.querySelector(".bh-compose");
  let dataPromise=null,all=[];
  const escapeKey=e=>{if(e.key==="Escape"&&!panel.hidden)close();};
  function open(){panel.hidden=false;launcher.setAttribute("aria-expanded","true");if(!messages.childElementCount)message("bot","Hi! I can search current teacher and EA listings, compare requirements and deadlines, and explain how to apply. What are you looking for?");input.focus();loadData();}
  function close(){panel.hidden=true;launcher.setAttribute("aria-expanded","false");launcher.focus();}
  launcher.addEventListener("click",()=>panel.hidden?open():close());panel.querySelector(".bh-close").addEventListener("click",close);document.addEventListener("keydown",escapeKey);
  panel.querySelectorAll(".bh-suggestions button").forEach(b=>b.addEventListener("click",()=>{input.value=b.textContent;form.requestSubmit();}));

  function message(who,text,items){
    const box=document.createElement("div");box.className="bh-msg "+who;
    const p=document.createElement("p");p.textContent=text;box.appendChild(p);
    if(items&&items.length){const list=document.createElement("div");list.className="bh-results";items.forEach(v=>{
      const card=document.createElement("div");card.className="bh-result";
      const link=document.createElement("a");link.textContent=v.title||"Vacancy";link.href=safeUrl(v.url)||"vacancies.html";link.target="_blank";link.rel="noopener";card.appendChild(link);
      const meta=document.createElement("small");meta.textContent=[v.school||v.employer,v.area,v.phase,v.subject,v.type,v.salary,v.closing?"Closes "+formatDate(v.closing):"Closing date not stated",v.posts&&v.posts!==""?"Posts: "+v.posts:""].filter(Boolean).join(" · ");card.appendChild(meta);
      const info=(v.instr||v.docs||"").trim();if(info){const detail=document.createElement("p");detail.textContent=info.length>210?info.slice(0,207)+"…":info;card.appendChild(detail);}
      list.appendChild(card);
    });box.appendChild(list);}
    messages.appendChild(box);messages.scrollTop=messages.scrollHeight;
  }
  function safeUrl(s){try{const u=new URL(s,location.href);return u.protocol==="https:"||u.protocol==="http:"?u.href:null;}catch(e){return null;}}
  function formatDate(s){const d=new Date(s+"T12:00:00");return Number.isNaN(d.getTime())?s:d.toLocaleDateString("en-ZA",{day:"numeric",month:"short",year:"numeric"});}
  function parseObjectLine(line){
    let out="",i=0,quoted=false,escaped=false;
    while(i<line.length){const ch=line[i];if(quoted){out+=ch;i++;if(escaped)escaped=false;else if(ch==="\\")escaped=true;else if(ch==='"')quoted=false;continue;}
      if(ch==='"'){quoted=true;out+=ch;i++;continue;}
      out+=ch;i++;
      if(ch==="{"||ch===","){let j=i;while(/\s/.test(line[j]||""))j++;const m=line.slice(j).match(/^([A-Za-z_$][\w$]*)\s*:/);if(m){out+=line.slice(i,j)+'"'+m[1]+'":';i=j+m[0].length;}}
    }
    return JSON.parse(out);
  }
  async function readFile(file){try{const r=await fetch(file,{cache:"no-cache"});if(!r.ok)throw Error("fetch");const text=await r.text();const result=[];for(const line of text.split(/\r?\n/)){if(!/^\s*\{\s*title\s*:/.test(line))continue;try{result.push(parseObjectLine(line.trim().replace(/,$/,"")));}catch(e){}}return result;}catch(e){return [];}}
  function loadData(){if(dataPromise)return dataPromise;dataPromise=Promise.all([readFile("vacancies.js"),readFile("ea_vacancies.js")]).then(a=>{const today=new Date();today.setHours(0,0,0,0);all=a.flat().filter(v=>!v.closing||new Date(v.closing+"T23:59:59")>=today);return all;});return dataPromise;}

  const stop=new Set("a an and are at be by can could do does for from find get give have help i in is it me my need of on or please show tell the to want was what when where which who with you your jobs vacancies vacancy post role roles assistant teacher educator education ea how apply opening openings available current live around near province school subject phase requirements requirement qualification qualifications deadline deadlines closing closes date soon this site".split(" "));
  const provinces=["gauteng","western cape","kwazulu-natal","eastern cape","free state","limpopo","mpumalanga","north west","northern cape"];
  function answer(text){
    const q=text.toLowerCase().replace(/[’']/g,"'").trim();
    if(/(whatsapp|contact|human|person|speak to|call|email)/.test(q))return{reply:"You can contact Bershley on WhatsApp at +27 66 555 8793 or email info@bershleygroup.online. For an application, use the contact details in the individual vacancy advert.",items:[]};
    if(/(beei|sa youth|education assistant programme|general school assistant programme)/.test(q))return{reply:"For government Education Assistant or General School Assistant recruitment, use the official SA Youth platform and follow the live Department of Basic Education announcement. Check the EA Vacancies page for the current guidance: ",link:"ea.html",label:"EA Vacancies",items:[]};
    if(/(sace|qualification|qualifications|requirement|requirements|matric|police clearance)/.test(q)&&!/(in |for |show |find )/.test(q))return{reply:"Requirements vary by advert. Qualified educator roles commonly require a recognised teaching qualification and SACE registration; assistant roles may ask for Matric, ECD study or child-protection checks. I can look up a specific role if you name the subject, school or area.",items:[]};
    if(/(how.*apply|application process|apply.*job|apply.*vacan)/.test(q)&&!/( in | for | at | near )/.test(q))return{reply:"Open a matching vacancy card to see the full advert, required documents, application method and contact details. Follow the employer’s instructions and confirm the deadline directly with them. You can also ask me to find a role by subject, school or province.",items:[]};
    const list=all;
    if(!list.length)return{reply:"I couldn’t load the vacancy listings just now. Please open the Vacancies or EA Vacancies page, or try again in a moment.",items:[]};
    const asksEA=/\b(ea|education assistant|general school assistant|teacher assistant|teaching assistant|assistant)\b/.test(q);
    const isEA=v=>/assistant|aftercare/i.test((v.title||"")+" "+(v.subject||"")+" "+(v.type||""));
    const asksTeacher=/\b(teacher|educator|teaching)\b/.test(q)&&!asksEA;
    const region=provinces.find(p=>q.includes(p));
    const scoped=list.filter(v=>(!region||String(v.area||"").toLowerCase().includes(region))&&(!asksEA||isEA(v))&&(!asksTeacher||!isEA(v)));
    if(/(how many|count|number of).*(vacan|post|job|role|opening)/.test(q)){
      const rows=scoped;
      return{reply:`I found ${rows.length.toLocaleString("en-ZA")} active listing${rows.length===1?"":"s"}${region?" in "+region:""}${ea?" matching assistant roles":""} on this site. Listings with no published closing date are included; check the advert before applying.`,items:[]};
    }
    if(/(closing soon|deadline soon|close soon|upcoming deadline|closing date)/.test(q)){const rows=list.filter(v=>v.closing).sort((a,b)=>a.closing.localeCompare(b.closing)).slice(0,5);return{reply:rows.length?"Here are the next listed closing dates:":"I don’t see a dated closing deadline in the current listings.",items:rows};}
    const raw=q.split(/[^a-z0-9+#-]+/).filter(w=>w.length>2&&!stop.has(w));
    const keys=[...new Set(raw)];
    let rows=scoped.map(v=>{const fields=[v.title,v.school,v.employer,v.area,v.phase,v.subject,v.type,v.salary?"salary "+v.salary:"salary not stated",v.overview,v.docs].filter(Boolean).join(" ").toLowerCase();let score=0;keys.forEach(k=>{if(fields.includes(k))score+=/subject|phase|title/i.test(k)?2:1;});return{v,score};}).filter(x=>x.score>0).sort((a,b)=>b.score-a.score||String(a.v.closing||"9999").localeCompare(String(b.v.closing||"9999"))).slice(0,5).map(x=>x.v);
    if(!rows.length&&!keys.length)rows=scoped.slice(0,5);
    if(rows.length)return{reply:`I found ${rows.length===5?"these matching posts":"these matching posts"}. Open a title for the full advert and application link:`,items:rows};
    if(/(apply|application)/.test(q))return{reply:"Tell me the role, subject or province and I’ll look for matching posts. Each vacancy’s full advert includes its application steps.",items:[]};
    return{reply:"I couldn’t find a close match in the current listings. Try a subject, school name, phase or province (for example, “maths teacher in Gauteng”). For general application help, ask “How do I apply?”",items:[]};
  }
  form.addEventListener("submit",async e=>{e.preventDefault();const q=input.value.trim();if(!q)return;input.value="";message("user",q);const wait=document.createElement("div");wait.className="bh-msg bot";wait.textContent="Checking the listings…";messages.appendChild(wait);messages.scrollTop=messages.scrollHeight;await loadData();wait.remove();const a=answer(q);message("bot",a.reply,a.items);if(a.link){const box=messages.lastElementChild;const link=document.createElement("a");link.href=a.link;link.textContent=a.label;link.style.color="var(--accent)";box.appendChild(link);}});
})();
