// Shared site behaviour: WhatsApp links, header, menu, theme, year, reveal animations

// Light/dark theme — follows the device setting automatically; the header button is a manual override.
// The inline <head> script on each page sets <html data-theme> before first paint to avoid a flash.
const THEME_KEY = "bershley-theme";
const sysLight = matchMedia("(prefers-color-scheme: light)");
function applyTheme(t){
  document.documentElement.dataset.theme = t;
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", t === "light" ? "#f7f7f9" : "#09090b");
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

// WhatsApp deep links
document.querySelectorAll("[data-wa]").forEach(el => {
  el.href = waLink(el.dataset.wa); el.target = "_blank"; el.rel = "noopener";
});

// Header
const header = document.getElementById("header");
addEventListener("scroll", () => header.classList.toggle("scrolled", scrollY > 50));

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
if ("IntersectionObserver" in window) {
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  }), {threshold: 0, rootMargin: "0px 0px -40px 0px"});
  revealEls.forEach(el => io.observe(el));
}
// Safety net: never leave content invisible — reveal everything shortly after load
setTimeout(() => revealEls.forEach(el => el.classList.add("in")), 2500);
