document.addEventListener("DOMContentLoaded", () => {
  const reveal = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add("visible"); reveal.unobserve(e.target); }
  }), {threshold: .12});
  document.querySelectorAll(".reveal").forEach(el => reveal.observe(el));
  const toggle = document.querySelector(".mobile-toggle");
  if (toggle) toggle.addEventListener("click", () => document.querySelector(".nav-links").classList.toggle("open"));
  document.querySelectorAll(".flash").forEach(el => setTimeout(() => {el.style.opacity="0"; el.style.transform="translateY(-8px)"; setTimeout(()=>el.remove(),350)}, 3500));
  document.querySelectorAll(".add-btn").forEach(btn => btn.addEventListener("click", () => {
    btn.classList.add("pop"); setTimeout(()=>btn.classList.remove("pop"), 250);
  }));
});