document.addEventListener("DOMContentLoaded", () => {
  const root = document.getElementById("awareRoot");
  const tabs = document.querySelectorAll(".tab");
  const panels = document.querySelectorAll(".tab-panel");

  function show(panelId) {
    tabs.forEach((t) => t.classList.toggle("active", t.dataset.panel === panelId));
    panels.forEach((p) => (p.hidden = p.id !== panelId));
  }
  tabs.forEach((t) => t.addEventListener("click", () => show(t.dataset.panel)));
  show(root.dataset.start === "quiz" ? "panel-quiz" : "panel-lessons");

  // Quiz progress and unanswered highlighting
  const form = document.getElementById("quizForm");
  if (!form) return;
  const cards = form.querySelectorAll(".q-card");
  const bar = document.getElementById("progressBar");
  const text = document.getElementById("progressText");

  function update() {
    let done = 0;
    cards.forEach((c) => {
      if (c.querySelector("input:checked")) { done++; c.classList.remove("missing"); }
    });
    bar.style.width = (done / cards.length * 100) + "%";
    text.textContent = done + " of " + cards.length + " answered";
  }
  form.addEventListener("change", update);
  update();

  form.addEventListener("submit", (e) => {
    let first = null;
    cards.forEach((c) => {
      if (!c.querySelector("input:checked")) {
        c.classList.add("missing");
        if (!first) first = c;
      }
    });
    if (first) { e.preventDefault(); first.scrollIntoView({ behavior: "smooth", block: "center" }); }
  });
});