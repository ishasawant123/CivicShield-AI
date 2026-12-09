document.addEventListener("DOMContentLoaded", () => {
  // Show / hide password buttons
  document.querySelectorAll(".pw-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = document.getElementById(btn.dataset.target);
      const hidden = input.type === "password";
      input.type = hidden ? "text" : "password";
      btn.textContent = hidden ? "Hide" : "Show";
    });
  });

  // Password strength meter (register page only)
  const pw = document.getElementById("password");
  const bar = document.getElementById("strengthBar");
  const text = document.getElementById("strengthText");
  const confirm = document.getElementById("confirm_password");
  const match = document.getElementById("matchText");

  if (pw && bar) {
    pw.addEventListener("input", () => {
      const v = pw.value;
      let score = 0;
      if (v.length >= 8) score++;
      if (v.length >= 12) score++;
      if (/[a-z]/.test(v) && /[A-Z]/.test(v)) score++;
      if (/\d/.test(v)) score++;
      if (/[^A-Za-z0-9]/.test(v)) score++;

      const levels = [
        { w: "0%",   c: "transparent", t: "Use at least 8 characters." },
        { w: "25%",  c: "#dc2626",     t: "Weak" },
        { w: "50%",  c: "#f59e0b",     t: "Fair" },
        { w: "75%",  c: "#16a34a",     t: "Good" },
        { w: "100%", c: "#15803d",     t: "Strong" },
      ];
      const lvl = v.length === 0 ? levels[0] : levels[Math.min(Math.max(score - 1, 1), 4)];
      bar.style.width = lvl.w;
      bar.style.background = lvl.c;
      text.textContent = lvl.t;
      checkMatch();
    });
  }

  function checkMatch() {
    if (!confirm || !match) return;
    if (!confirm.value) { match.textContent = ""; return; }
    const ok = pw.value === confirm.value;
    match.textContent = ok ? "Passwords match" : "Passwords do not match";
    match.className = "hint " + (ok ? "ok" : "bad");
  }
  if (confirm) confirm.addEventListener("input", checkMatch);
});