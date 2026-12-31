// Shared site behaviour: WhatsApp links, header, menu, theme, year, reveal animations

// Light/dark theme — follows the device setting automatically; the header button is a manual override.
// The inline <head> script on each page sets <html data-theme> before first paint to avoid a flash.
const THEME_KEY = "bershley-theme";
const sysLight = matchMedia("(prefers-color-scheme: light)");
function applyTheme(t){
  document.documentElement.dataset.theme = t;
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", t === "light" ? "#f6f4ee" : "#09090b");
  const btn = document.getElementById("themeBtn");
  if (btn) btn.textContent = t === "light" ? "🌙" : "☀️";
}
applyTheme(document.documentElement.dataset.theme || (sysLight.matches ? "light" : "dark"));
const themeBtn = document.getElementById("themeBtn");
if (themeBtn) themeBtn.addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
  try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
  applyTheme(next);
});
// If the user hasn't chosen manually, keep following the device setting live
sysLight.addEventListener("change", e => {
  let stored = null;
  try { stored = localStorage.getItem(THEME_KEY); } catch (err) {}
  if (!stored) applyTheme(e.matches ? "light" : "dark");
});
const WA = "27665558793";
const waLink = msg => `https://wa.me/${WA}?text=${encodeURIComponent(msg)}`;

// Light, decorative firecracker bursts across every page and for every visitor.
const firecrackerLayer = document.createElement("div");
firecrackerLayer.className = "firecracker-layer";
firecrackerLayer.setAttribute("aria-hidden", "true");
firecrackerLayer.innerHTML = '<i class="firecracker firecracker-gold"></i><i class="firecracker firecracker-green"></i><i class="firecracker firecracker-blue"></i><i class="firecracker firecracker-orange"></i>';
document.body.appendChild(firecrackerLayer);

// WhatsApp deep links
document.querySelectorAll("[data-wa]").forEach(el => {
  el.href = waLink(el.dataset.wa); el.target = "_blank"; el.rel = "noopener";
});

// Header + scroll progress
const header = document.getElementById("header");
const scrollBar = document.createElement("div");
scrollBar.id = "scrollBar";
document.body.appendChild(scrollBar);
function onScroll(){
  header.classList.toggle("scrolled", scrollY > 50);
  const h = document.documentElement.scrollHeight - innerHeight;
  scrollBar.style.width = (h > 0 ? (scrollY / h) * 100 : 0) + "%";
}
addEventListener("scroll", onScroll, {passive:true});
onScroll();

// Mobile hamburger menu — single source of truth for open/close behaviour
const nav = document.getElementById("navLinks");
const menuBtn = document.getElementById("menuBtn");
function setMenu(open){
  nav.classList.toggle("open", open);
  document.body.classList.toggle("menu-open", open);
  if (menuBtn) menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
}
if (menuBtn) menuBtn.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
nav.querySelectorAll("a").forEach(a => a.addEventListener("click", () => setMenu(false)));
document.addEventListener("keydown", e => { if (e.key === "Escape" && nav.classList.contains("open")) setMenu(false); });
window.addEventListener("resize", () => { if (window.innerWidth > 820) setMenu(false); });

// Footer year
const yr = document.getElementById("yr");
if (yr) yr.textContent = new Date().getFullYear();

// Scroll reveal — robust: elements are only hidden by JS, and always revealed even if the observer misbehaves
const revealEls = [...document.querySelectorAll("section .card, section h2, .step-num, .stat")];
revealEls.forEach(el => el.classList.add("reveal"));
// Stagger: cards inside the same section cascade in one after another
revealEls.forEach(el => {
  const group = el.closest("section").querySelectorAll(".reveal");
  const i = [...group].indexOf(el);
  if (i > -1) el.style.transitionDelay = Math.min((i % 8) * 70, 490) + "ms";
});
if ("IntersectionObserver" in window) {
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  }), {threshold: 0, rootMargin: "0px 0px -40px 0px"});
  revealEls.forEach(el => io.observe(el));
}
// Safety net: never leave content invisible — reveal everything shortly after load
setTimeout(() => revealEls.forEach(el => el.classList.add("in")), 2500);

// Live teaching-vacancy counter from the same published feed (with daily expiry).
(function () {
  const el = document.getElementById("liveStat");
  if (!el) return;
  const p = new Intl.DateTimeFormat("en-CA", {timeZone:"Africa/Johannesburg",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(new Date());
  const get = type => p.find(x => x.type === type).value;
  const today = get("year") + "-" + get("month") + "-" + get("day");
  fetch("vacancy-counts.json", {cache:"no-store"}).then(r => {
    if (!r.ok) throw new Error("Count feed unavailable");
    return r.json();
  }).then(data => {
    if (!Number.isInteger(data.undated) || !data.closingDates) return;
    const n = Object.entries(data.closingDates).reduce((sum,[day,count]) =>
      day >= today && Number.isInteger(count) ? sum + count : sum, data.undated);
    el.textContent = n.toLocaleString("en-ZA");
  }).catch(() => {}); // Keep the published HTML fallback if the request fails.
})();
