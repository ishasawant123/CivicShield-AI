document.addEventListener("DOMContentLoaded", () => {
  const COLORS = {
    submitted: "#3b82f6", under_review: "#f59e0b", in_progress: "#8b5cf6",
    resolved: "#16a34a", rejected: "#dc2626",
  };

  const map = L.map("map").setView([18.6279, 73.8009], 12); // Pimpri-Chinchwad
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);

  const layer = L.layerGroup().addTo(map);
  const count = document.getElementById("mapCount");
  const fCategory = document.getElementById("fCategory");
  const fStatus = document.getElementById("fStatus");

  function line(label, value) {
    const div = document.createElement("div");
    const b = document.createElement("strong");
    b.textContent = label + " ";
    div.appendChild(b);
    div.appendChild(document.createTextNode(value));
    return div;
  }

  function popup(i) {
    const box = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = i.id;
    box.appendChild(title);
    box.appendChild(line("Type:", i.category));
    box.appendChild(line("Status:", i.status_label));
    box.appendChild(line("Reported:", i.date));
    if (i.address) box.appendChild(line("Location:", i.address));
    return box;
  }

  async function load() {
    const params = new URLSearchParams();
    if (fCategory.value) params.set("category", fCategory.value);
    if (fStatus.value) params.set("status", fStatus.value);

    layer.clearLayers();
    count.textContent = "Loading...";
    try {
      const res = await fetch("/api/map-issues?" + params.toString());
      if (!res.ok) throw new Error();
      const items = await res.json();

      const points = [];
      items.forEach((i) => {
        L.circleMarker([i.lat, i.lng], {
          radius: 9, color: "#fff", weight: 2,
          fillColor: COLORS[i.status] || "#64748b", fillOpacity: 0.95,
        }).bindPopup(popup(i)).addTo(layer);
        points.push([i.lat, i.lng]);
      });

      count.textContent = items.length + " issue(s) shown";
      if (points.length) map.fitBounds(points, { padding: [40, 40], maxZoom: 16 });
    } catch (e) {
      count.textContent = "Could not load issues. Please reload the page.";
    }
  }

  fCategory.addEventListener("change", load);
  fStatus.addEventListener("change", load);
  load();
});