document.addEventListener("DOMContentLoaded", () => {
  const photo = document.getElementById("photo");
  const preview = document.getElementById("preview");
  const photoError = document.getElementById("photoError");
  const btn = document.getElementById("analyzeBtn");
  const box = document.getElementById("aiResult");

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  photo.addEventListener("change", () => {
    photoError.textContent = "";
    preview.hidden = true;
    box.hidden = true;
    btn.disabled = true;
    const file = photo.files[0];
    if (!file) return;

    if (!["image/jpeg", "image/png"].includes(file.type)) {
      photoError.textContent = "Only JPG or PNG photos are allowed.";
      photo.value = "";
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      photoError.textContent = "Photo is larger than 5 MB.";
      photo.value = "";
      return;
    }
    preview.src = URL.createObjectURL(file);
    preview.hidden = false;
    btn.disabled = false;
  });

  function show(children, cls) {
    box.className = "ai-result " + (cls || "");
    box.replaceChildren(...children);
    box.hidden = false;
  }

  btn.addEventListener("click", async () => {
    const file = photo.files[0];
    if (!file) return;
    btn.disabled = true;
    btn.textContent = "Analyzing...";
    box.hidden = true;

    const fd = new FormData();
    fd.append("photo", file);

    try {
      const res = await fetch("/api/classify-image", { method: "POST", body: fd });
      const d = await res.json();

      if (!res.ok) {
        show([el("p", "", d.error || "Something went wrong.")], "ai-bad");
      } else if (!d.available) {
        show([
          el("p", "", "AI suggestions are not available yet because the model has not been trained."),
          el("p", "hint", "You can still report the issue and choose the category yourself."),
          Object.assign(el("a", "btn btn-primary", "Report an issue"), { href: "/report-issue" }),
        ], "ai-warn");
      } else if (!d.suggestion) {
        show([
          el("p", "", "The AI is not sure what this photo shows. Please choose the category yourself."),
          Object.assign(el("a", "btn btn-primary", "Report an issue"), { href: "/report-issue" }),
        ], "ai-warn");
      } else {
        const kids = [
          el("h3", "", "Suggested: " + d.suggestion.label),
          el("p", "hint", "Confidence: " + d.suggestion.confidence + "%"),
        ];
        const ul = el("ul", "plain");
        d.predictions.forEach((p) => ul.appendChild(el("li", "", p.label + " — " + p.confidence + "%")));
        kids.push(ul);
        kids.push(el("p", "hint", "Check this against your photo. Re-attach the photo on the report page."));
        kids.push(Object.assign(
          el("a", "btn btn-primary", "Report as " + d.suggestion.label),
          { href: "/report-issue?category=" + encodeURIComponent(d.suggestion.key) }));
        show(kids, "ai-ok");
      }
    } catch (e) {
      show([el("p", "", "Could not reach the server. Please try again.")], "ai-bad");
    } finally {
      btn.disabled = false;
      btn.textContent = "Analyze photo";
    }
  });
});