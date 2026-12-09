document.addEventListener("DOMContentLoaded", () => {
  const tabs = document.querySelectorAll(".tab");
  const panels = document.querySelectorAll(".tab-panel");
  const box = document.getElementById("resultBox");

  const TITLES = {
    low: "No obvious warning signs found",
    medium: "Suspicious: be careful",
    high: "High risk: likely a scam",
  };

  // Tabs
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.toggle("active", t === tab));
      panels.forEach((p) => (p.hidden = p.id !== tab.dataset.panel));
      box.hidden = true;
    });
  });

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function showError(message) {
    box.className = "threat-result result-error";
    box.replaceChildren(el("p", "", message));
    box.hidden = false;
  }

  // Build the result with textContent only (never innerHTML)
  function render(data) {
    box.className = "threat-result result-" + data.risk_level;
    box.replaceChildren();

    box.appendChild(el("h3", "", TITLES[data.risk_level]));
    box.appendChild(el("p", "score-line", "Risk score: " + data.score + "/100"));

    if (data.indicators.length) {
      box.appendChild(el("h4", "", "Warning signs found"));
      const ul = el("ul", "indicators");
      data.indicators.forEach((i) => {
        const li = el("li");
        li.appendChild(el("span", "sev sev-" + i.severity, i.severity));
        li.appendChild(el("strong", "", " " + i.title));
        li.appendChild(el("div", "ind-detail", i.detail));
        ul.appendChild(li);
      });
      box.appendChild(ul);
    } else {
      box.appendChild(el("p", "", "No common warning signs were detected."));
    }

    box.appendChild(el("h4", "", "What to do next"));
    const ol = el("ol", "steps");
    data.next_steps.forEach((s) => ol.appendChild(el("li", "", s)));
    box.appendChild(ol);

    box.appendChild(el("p", "disclaimer",
      "This is an automated check based on common patterns. It can miss new scams " +
      "and can occasionally flag genuine messages. Use your own judgement."));
    box.hidden = false;
    box.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  async function analyze(type, content, button) {
    if (!content.trim()) {
      showError("Please enter something to analyze.");
      return;
    }
    const label = button.textContent;
    button.disabled = true;
    button.textContent = "Analyzing...";
    box.hidden = true;

    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type, content }),
      });
      const data = await res.json();
      if (!res.ok) showError(data.error || "Something went wrong.");
      else render(data);
    } catch (err) {
      showError("Could not reach the server. Please try again.");
    } finally {
      button.disabled = false;
      button.textContent = label;
    }
  }

  const msgBtn = document.getElementById("messageBtn");
  const urlBtn = document.getElementById("urlBtn");
  msgBtn.addEventListener("click", () =>
    analyze("message", document.getElementById("messageInput").value, msgBtn));
  urlBtn.addEventListener("click", () =>
    analyze("url", document.getElementById("urlInput").value, urlBtn));
});