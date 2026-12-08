document.addEventListener("DOMContentLoaded", () => {
  const b = document.getElementById("burger"), s = document.getElementById("sidebar");
  if (b) b.onclick = () => s.classList.toggle("open");
  document.querySelectorAll("[data-confirm]").forEach(el => el.addEventListener("click", e => {
    if (!confirm(el.dataset.confirm)) e.preventDefault();
  }));
  document.querySelectorAll(".toast").forEach(t => setTimeout(() => t.remove(), 5000));
  document.querySelectorAll("[data-view]").forEach(a => a.addEventListener("click", e => {
    e.preventDefault();
    document.querySelectorAll("[data-view]").forEach(x => x.classList.toggle("active", x === a));
    document.getElementById("v-cards").classList.toggle("hide", a.dataset.view !== "cards");
    document.getElementById("v-map").classList.toggle("hide", a.dataset.view !== "map");
  }));
  document.querySelectorAll(".pin").forEach(p => p.addEventListener("click", () => {
    document.getElementById("pinfo").textContent = p.dataset.info;
    document.querySelectorAll(".pin").forEach(x => {
      x.classList.toggle("on", x === p);
      x.setAttribute("aria-pressed", String(x === p));
    });
  }));
});
