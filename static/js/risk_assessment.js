document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("assessForm");
  if (!form) return;

  const cards = form.querySelectorAll(".q-card");
  const bar = document.getElementById("progressBar");
  const text = document.getElementById("progressText");

  function update() {
    let done = 0;
    cards.forEach((card) => {
      if (card.querySelector("input:checked")) {
        done++;
        card.classList.remove("missing");
      }
    });
    bar.style.width = (done / cards.length * 100) + "%";
    text.textContent = done + " of " + cards.length + " answered";
  }

  form.addEventListener("change", update);
  update();

  // Stop submit and highlight unanswered questions
  form.addEventListener("submit", (e) => {
    let firstMissing = null;
    cards.forEach((card) => {
      if (!card.querySelector("input:checked")) {
        card.classList.add("missing");
        if (!firstMissing) firstMissing = card;
      }
    });
    if (firstMissing) {
      e.preventDefault();
      firstMissing.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  });
});