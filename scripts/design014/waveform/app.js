"use strict";
const $ = id => document.getElementById(id);
const status = message => { $("status").textContent = message; };
let selected = null;
async function api(path, options) {
  const r = await fetch(path, options);
  const body = await r.json();
  if (!r.ok) throw new Error(body.error || "Request failed");
  return body;
}
function draw(report) {
  selected = report.id;
  $("name").textContent = report.filename;
  $("summary").textContent = report.channels + " channel(s) · " + report.sample_rate + " Hz · " + report.duration_seconds + " seconds";
  $("charts").replaceChildren();
  for (const [i, channel] of report.channel_stats.entries()) {
    const p = document.createElement("p");
    p.textContent = "Channel " + (i + 1) + " · peak " + channel.peak + " · RMS " + channel.rms;
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 640 144");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Channel " + (i + 1) + " minimum and maximum sample envelope");
    const path = document.createElementNS(ns, "path");
    const y = v => (72 - v / 32768 * 68).toFixed(2);
    path.setAttribute("d", channel.bins.map(([lo, hi], j) => {
      const x = ((j + .5) / channel.bins.length * 640).toFixed(2);
      return "M" + x + " " + y(lo) + "V" + y(hi);
    }).join(" "));
    path.setAttribute("stroke", "#275d55");
    path.setAttribute("stroke-width", Math.min(4, 640/channel.bins.length));
    svg.append(path);
    $("charts").append(p, svg);
  }
  $("export").href = "/api/reports/" + report.id + "/csv";
  $("export").hidden = $("delete").hidden = false;
}
async function refresh() {
  const reports = await api("/api/reports");
  $("reports").replaceChildren();
  for (const report of reports) {
    const li = document.createElement("li");
    const button = document.createElement("button");
    button.textContent = report.filename + " · " + report.duration_seconds + " s";
    button.addEventListener("click", async () => {
      try { draw(await api("/api/reports/" + report.id)); status(""); }
      catch (error) { status(error.message); }
    });
    li.append(button); $("reports").append(li);
  }
  if (!reports.length) $("reports").textContent = "No saved reports yet.";
}
$("analyse").addEventListener("click", async () => {
  const file = $("audio").files[0];
  if (!file) return status("Choose a WAV file first.");
  if (file.size > 8 * 1024 * 1024) return status("File exceeds 8 MiB.");
  $("analyse").disabled = true;
  status("Analysing…");
  try {
    draw(await api("/api/reports", {method:"POST", headers:{"Content-Type":"audio/wav","X-Filename":encodeURIComponent(file.name)}, body:file}));
    await refresh(); status("Report saved.");
  } catch (error) { status(error.message); }
  finally { $("analyse").disabled = false; }
});
$("delete").addEventListener("click", async () => {
  if (!selected) return;
  try {
    await api("/api/reports/" + selected, {method:"DELETE"});
    selected = null; $("charts").replaceChildren(); $("name").textContent = "Waveform";
    $("summary").textContent = "Select or upload a report.";
    $("export").hidden = $("delete").hidden = true;
    await refresh(); status("Report deleted.");
  } catch (error) { status(error.message); }
});
refresh().catch(error => status(error.message));
