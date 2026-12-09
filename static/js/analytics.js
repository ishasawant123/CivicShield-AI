document.addEventListener("DOMContentLoaded", () => {
  const data = JSON.parse(document.getElementById("analyticsData").textContent);

  function chart(canvasId, type, set, colors, opts = {}) {
    const canvas = document.getElementById(canvasId);
    const total = set.values.reduce((a, b) => a + b, 0);

    if (total === 0) {                       // nothing to draw yet
      const p = document.createElement("p");
      p.className = "empty-note";
      p.textContent = "No data yet.";
      canvas.replaceWith(p);
      return;
    }

    const isCircle = type === "doughnut";
    new Chart(canvas, {
      type,
      data: {
        labels: set.labels,
        datasets: [{
          data: set.values,
          backgroundColor: colors,
          borderColor: type === "line" ? colors : undefined,
          tension: 0.3,
          fill: false,
        }],
      },
      options: {
        responsive: true,
        indexAxis: opts.horizontal ? "y" : "x",
        plugins: { legend: { display: isCircle, position: "bottom" } },
        scales: isCircle ? {} : {
          [opts.horizontal ? "x" : "y"]: {
            beginAtZero: true,
            ticks: { precision: 0 },           // whole numbers only
          },
        },
      },
    });
  }

  const teal = "#0f766e", purple = "#7c3aed";
  const palette = ["#0f766e", "#14b8a6", "#5eead4", "#99f6e4", "#ccfbf1"];

  chart("chCategories", "bar", data.categories, teal);
  chart("chStatus", "doughnut", data.status,
        ["#3b82f6", "#f59e0b", "#8b5cf6", "#16a34a", "#dc2626"]);
  chart("chMonths", "line", data.months, teal);

  chart("chResults", "doughnut", data.results, ["#16a34a", "#f59e0b", "#dc2626"]);
  chart("chThreats", "doughnut", data.threats, ["#16a34a", "#f59e0b", "#dc2626"]);
  chart("chConcerns", "bar", data.concerns, purple, { horizontal: true });
});