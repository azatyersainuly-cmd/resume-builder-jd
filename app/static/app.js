// Resume Builder UI - submits the form, renders a preview, handles export.

const $ = (id) => document.getElementById(id);
let currentResume = null;

const form = $("generate-form");
const progress = $("progress");
const errBox = $("error");
const outBox = $("output");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  await generate();
});

$("regenerate").addEventListener("click", async () => {
  await generate();
});

$("download-pdf").addEventListener("click", async () => {
  if (!currentResume) return;
  await downloadExport("pdf", currentResume);
});

$("download-docx").addEventListener("click", async () => {
  if (!currentResume) return;
  await downloadExport("docx", currentResume);
});

async function generate() {
  errBox.hidden = true;
  outBox.hidden = true;
  progress.hidden = false;
  const btn = $("generate-btn");
  btn.disabled = true;

  try {
    const fd = new FormData();
    const file = $("resume").files[0];
    if (!file) throw new Error("Please choose a resume file.");
    fd.append("resume", file);
    fd.append("jd", $("jd").value);

    const resp = await fetch("/api/generate", { method: "POST", body: fd });
    if (!resp.ok) {
      const errText = await safeErr(resp);
      throw new Error(errText);
    }
    const data = await resp.json();
    currentResume = data.resume;
    renderScore(data.ats);
    renderPreview(data.resume);
    outBox.hidden = false;
    outBox.scrollIntoView({ behavior: "smooth" });
  } catch (err) {
    errBox.textContent = String(err.message || err);
    errBox.hidden = false;
  } finally {
    progress.hidden = true;
    btn.disabled = false;
  }
}

async function safeErr(resp) {
  try {
    const j = await resp.json();
    return j.detail || resp.statusText;
  } catch {
    return resp.statusText;
  }
}

function renderScore(ats) {
  const val = $("score-value");
  val.textContent = ats.score.toFixed(1) + "%";
  val.classList.remove("low", "mid");
  if (ats.score < 60) val.classList.add("low");
  else if (ats.score < 85) val.classList.add("mid");
  $("matched-count").textContent = ats.matched_keywords.length;
  $("total-count").textContent = ats.total_keywords;

  $("matched-list").innerHTML = ats.matched_keywords
    .map((k) => `<span class="kw">${escapeHtml(k)}</span>`).join("");
  $("missing-list").innerHTML = ats.missing_keywords
    .map((k) => `<span class="kw missing">${escapeHtml(k)}</span>`).join("");
}

function renderPreview(r) {
  const bits = [];
  bits.push(`<h1>${escapeHtml(r.name)}</h1>`);
  if (r.headline) bits.push(`<p class="headline">${escapeHtml(r.headline)}</p>`);
  const c = r.contact || {};
  const contact = [c.location, c.email, c.phone, c.website, c.linkedin, c.github]
    .filter(Boolean).map(escapeHtml).join(" | ");
  if (contact) bits.push(`<p class="contact">${contact}</p>`);
  if (r.summary) {
    bits.push(`<h2>Professional Summary</h2><p>${escapeHtml(r.summary)}</p>`);
  }
  if (r.skills && r.skills.length) {
    bits.push(`<h2>Skills</h2><p>${r.skills.map(escapeHtml).join(", ")}</p>`);
  }
  if (r.experience && r.experience.length) {
    bits.push(`<h2>Experience</h2>`);
    for (const e of r.experience) {
      bits.push(`<p class="role">${escapeHtml(e.title)} - ${escapeHtml(e.company)}</p>`);
      const meta = [e.location, e.dates].filter(Boolean).map(escapeHtml).join(" | ");
      if (meta) bits.push(`<p class="meta">${meta}</p>`);
      if (e.bullets && e.bullets.length) {
        bits.push(`<ul>${e.bullets.map((b) => `<li>${escapeHtml(b)}</li>`).join("")}</ul>`);
      }
    }
  }
  if (r.projects && r.projects.length) {
    bits.push(`<h2>Projects</h2>`);
    for (const p of r.projects) {
      const head = escapeHtml(p.name) + (p.url ? ` - <a href="${escapeAttr(p.url)}">${escapeHtml(p.url)}</a>` : "");
      bits.push(`<p class="role">${head}</p>`);
      if (p.bullets && p.bullets.length) {
        bits.push(`<ul>${p.bullets.map((b) => `<li>${escapeHtml(b)}</li>`).join("")}</ul>`);
      }
      if (p.tools && p.tools.length) {
        bits.push(`<p class="meta">Tools: ${p.tools.map(escapeHtml).join(", ")}</p>`);
      }
    }
  }
  if (r.education && r.education.length) {
    bits.push(`<h2>Education</h2>`);
    for (const e of r.education) {
      bits.push(`<p class="role">${escapeHtml(e.degree)} - ${escapeHtml(e.institution)}</p>`);
      const meta = [e.location, e.dates].filter(Boolean).map(escapeHtml).join(" | ");
      if (meta) bits.push(`<p class="meta">${meta}</p>`);
    }
  }
  if (r.certifications && r.certifications.length) {
    bits.push(`<h2>Certifications</h2>`);
    for (const c of r.certifications) {
      bits.push(`<p>${escapeHtml(c.name)} - ${escapeHtml(c.issuer)} (${escapeHtml(c.date)})</p>`);
    }
  }
  $("preview").innerHTML = bits.join("");
}

async function downloadExport(kind, resume) {
  const resp = await fetch(`/api/export/${kind}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(resume),
  });
  if (!resp.ok) {
    errBox.textContent = "Export failed: " + (await safeErr(resp));
    errBox.hidden = false;
    return;
  }
  const blob = await resp.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${(resume.name || "resume").replace(/\s+/g, "_")}_resume.${kind}`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

function escapeHtml(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}
function escapeAttr(s) { return escapeHtml(s); }
