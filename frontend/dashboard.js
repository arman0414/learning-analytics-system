let lineChart;
let barChart;

async function loadStudents() {
  const res = await fetch("/api/students");
  const data = await res.json();
  const sel = document.getElementById("studentSelect");
  sel.innerHTML = "";
  for (const s of data) {
    const opt = document.createElement("option");
    opt.value = s.id;
    opt.textContent = `${s.name} (#${s.id})`;
    sel.appendChild(opt);
  }
}

async function loadDashboard() {
  const res = await fetch("/api/dashboard");
  const d = await res.json();

  const labels = Object.keys(d.avg_scores_by_subject);
  const vals = Object.values(d.avg_scores_by_subject);

  const ctxBar = document.getElementById("barChart").getContext("2d");
  if (barChart) barChart.destroy();
  barChart = new Chart(ctxBar, {
    type: "bar",
    data: {
      labels,
      datasets: [{ label: "Avg score", data: vals, backgroundColor: "#3b5bfd88" }],
    },
    options: { responsive: true, plugins: { legend: { display: false } } },
  });

  const tbody = document.querySelector("#board tbody");
  tbody.innerHTML = "";
  d.top_students.forEach((row, idx) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${idx + 1}</td><td>${row.student_id}</td><td>${row.avg}</td>`;
    tbody.appendChild(tr);
  });
}

async function loadStudentCharts(sid) {
  const res = await fetch(`/api/performance/${sid}`);
  const body = await res.json();
  const scores = body.scores || [];
  const byWeek = {};
  for (const r of scores) {
    byWeek[r.week] = byWeek[r.week] || [];
    byWeek[r.week].push(r.score);
  }
  const weeks = Object.keys(byWeek).sort((a, b) => Number(a) - Number(b));
  const series = weeks.map((w) => {
    const arr = byWeek[w];
    return arr.reduce((a, b) => a + b, 0) / arr.length;
  });

  const ctxLine = document.getElementById("lineChart").getContext("2d");
  if (lineChart) lineChart.destroy();
  lineChart = new Chart(ctxLine, {
    type: "line",
    data: {
      labels: weeks.map((w) => `W${w}`),
      datasets: [{ label: "Weekly avg", data: series, borderColor: "#3b5bfd", tension: 0.25 }],
    },
    options: { responsive: true },
  });

  const recRes = await fetch(`/api/recommendations?student_id=${sid}`);
  const recBody = await recRes.json();
  const ul = document.getElementById("recs");
  ul.innerHTML = "";
  for (const r of recBody.recommendations || []) {
    const li = document.createElement("li");
    li.innerHTML = `<strong>${r.message}</strong> — course ${r.course_id} · <a href="${r.resource}" target="_blank" rel="noreferrer">resource</a>`;
    ul.appendChild(li);
  }
}

async function init() {
  await loadStudents();
  await loadDashboard();
  const sel = document.getElementById("studentSelect");
  await loadStudentCharts(sel.value);
  sel.addEventListener("change", () => loadStudentCharts(sel.value));
  document.getElementById("refreshDash").addEventListener("click", loadDashboard);
}

window.addEventListener("DOMContentLoaded", init);
