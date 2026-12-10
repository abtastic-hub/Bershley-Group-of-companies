// Shared site behaviour: WhatsApp links, header, menu, year, reveal animations
const WA = "27665558793";
const waLink = msg => `https://wa.me/${WA}?text=${encodeURIComponent(msg)}`;

// WhatsApp deep links
document.querySelectorAll("[data-wa]").forEach(el => {
  el.href = waLink(el.dataset.wa); el.target = "_blank"; el.rel = "noopener";
});

// Header
const header = document.getElementById("header");
addEventListener("scroll", () => header.classList.toggle("scrolled", scrollY > 50));

// Mobile menu
const nav = document.getElementById("navLinks");
const menuBtn = document.getElementById("menuBtn");
if (menuBtn) menuBtn.onclick = () => nav.classList.toggle("open");
nav.querySelectorAll("a").forEach(a => a.onclick = () => nav.classList.remove("open"));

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
