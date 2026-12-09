document.addEventListener("DOMContentLoaded", () => {
  // Mobile menu toggle
  const toggle = document.getElementById("menuToggle");
  const links = document.getElementById("navLinks");
  if (toggle && links) {
    toggle.addEventListener("click", () => links.classList.toggle("open"));
  }

  // Highlight the current page in the navbar
  const path = window.location.pathname;
  document.querySelectorAll(".nav-links > a").forEach((a) => {
    if (a.getAttribute("href") === path) a.classList.add("active");
  });

  // Auto-hide flash messages after 5 seconds
  document.querySelectorAll(".flash").forEach((msg) => {
    setTimeout(() => {
      msg.style.transition = "opacity 0.5s";
      msg.style.opacity = "0";
      setTimeout(() => msg.remove(), 500);
    }, 5000);
  });
});