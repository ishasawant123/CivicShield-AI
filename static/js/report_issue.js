document.addEventListener("DOMContentLoaded", () => {
  const desc = document.getElementById("description");
  const count = document.getElementById("charCount");
  const photo = document.getElementById("photo");
  const preview = document.getElementById("preview");
  const photoError = document.getElementById("photoError");
  const locBtn = document.getElementById("locBtn");
  const locStatus = document.getElementById("locStatus");
  const latInput = document.getElementById("latitude");
  const lngInput = document.getElementById("longitude");
  const aiBox = document.getElementById("aiBox");
  const aiInput = document.getElementById("ai_category");
  const categorySelect = document.getElementById("category");
  const addressInput = document.getElementById("address");

  async function suggest(file) {
    const fd = new FormData();
    fd.append("photo", file);
    try {
      const res = await fetch("/api/classify-image", { method: "POST", body: fd });
      const d = await res.json();
      if (!res.ok || !d.available || !d.suggestion) return;   // stay quiet

      aiInput.value = d.suggestion.key;
      const text = document.createElement("span");
      text.textContent = "🤖 AI suggests: " + d.suggestion.label +
        " (" + d.suggestion.confidence + "% confidence). Please check it. ";
      const useBtn = document.createElement("button");
      useBtn.type = "button";
      useBtn.className = "btn btn-outline";
      useBtn.textContent = "Use this category";
      useBtn.addEventListener("click", () => { categorySelect.value = d.suggestion.key; });
      aiBox.replaceChildren(text, useBtn);
      aiBox.hidden = false;
    } catch (e) { /* suggestion is optional */ }
  }

  // Character counter
  const updateCount = () => { count.textContent = desc.value.length; };
  desc.addEventListener("input", updateCount);
  updateCount();

  // Photo preview + basic checks (server re-checks everything)
  photo.addEventListener("change", () => {
    aiBox.hidden = true;
    aiInput.value = "";
    photoError.textContent = "";
    preview.hidden = true;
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
    suggest(file);
  });

  // Current location
  if (latInput.value && lngInput.value) {
    locStatus.textContent = "Location saved ✔";
    locStatus.className = "hint ok";
  }

  locBtn.addEventListener("click", () => {
    if (!navigator.geolocation) {
      locStatus.textContent = "Your browser does not support location.";
      locStatus.className = "hint bad";
      return;
    }
    locStatus.textContent = "Getting location...";
    locStatus.className = "hint";

    navigator.geolocation.getCurrentPosition(
            async (pos) => {
        const lat = pos.coords.latitude, lng = pos.coords.longitude;
        latInput.value = lat.toFixed(7);
        lngInput.value = lng.toFixed(7);
        locStatus.textContent = "Location captured ✔";
        locStatus.className = "hint ok";

        // Fill the address from the coordinates, only if the user hasn't typed one
        if (!addressInput.value.trim()) {
          try {
            const r = await fetch(
              "https://nominatim.openstreetmap.org/reverse?format=json&zoom=18&lat=" + lat + "&lon=" + lng
            );
            const d = await r.json();
            if (d.display_name) {
              addressInput.value = d.display_name.slice(0, 255);
              locStatus.textContent = "Location captured ✔ (address filled, please check it)";
            }
          } catch (e) { /* address stays empty; GPS is still saved */ }
        }
      },
      () => {
        locStatus.textContent = "Could not get location. Please type the address instead.";
        locStatus.className = "hint bad";
      }
    );
  });
});