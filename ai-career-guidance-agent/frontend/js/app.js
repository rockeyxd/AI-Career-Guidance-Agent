const state = {
  skills: ["Python", "PyTorch", "FastAPI", "SQL", "Git"],
  radarChart: null,
  chatHistory: [],
  latestData: null,
};

document.addEventListener("DOMContentLoaded", () => {
  checkBackendHealth();
  renderSkillChips();
  initTabs();
  initSkillHandlers();
  initPdfUpload();
  initSampleProfileLoader();
  initFormSubmit();
  initCoachChat();
  initCopyBullets();

  // Trigger initial synthesis on load for immediate visual polish
  runCareerSynthesis();
});

async function checkBackendHealth() {
  const pillText = document.getElementById("engine-status-text");
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    pillText.textContent = data.gemini_configured
      ? `LIVE GEMINI (${data.primary_model})`
      : "SMART SIMULATION MODE (Ready)";
  } catch {
    pillText.textContent = "OFFLINE PREVIEW";
  }
}

function initTabs() {
  const buttons = document.querySelectorAll(".tab-btn");
  const contents = document.querySelectorAll(".tab-content");

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      buttons.forEach((b) => b.classList.remove("active"));
      contents.forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.tab).classList.add("active");
    });
  });
}

function renderSkillChips() {
  const container = document.getElementById("skill-chips");
  container.innerHTML = "";
  state.skills.forEach((skill, idx) => {
    const chip = document.createElement("span");
    chip.className = "skill-chip";
    chip.innerHTML = `${escapeHtml(skill)} <button type="button" aria-label="Remove">&times;</button>`;
    chip.querySelector("button").addEventListener("click", () => {
      state.skills.splice(idx, 1);
      renderSkillChips();
    });
    container.appendChild(chip);
  });
}

function initSkillHandlers() {
  const input = document.getElementById("skill-entry");
  const addBtn = document.getElementById("btn-add-skill");

  const addSkill = () => {
    const val = input.value.trim();
    if (val && !state.skills.includes(val)) {
      state.skills.push(val);
      renderSkillChips();
    }
    input.value = "";
  };

  addBtn.addEventListener("click", addSkill);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      addSkill();
    }
  });
}

function initPdfUpload() {
  const uploadInput = document.getElementById("pdf-upload");
  const summaryBox = document.getElementById("resume_summary");

  uploadInput.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);
    summaryBox.value = `Extracting text from ${file.name}...`;

    try {
      const res = await fetch("/api/parse-resume", {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error("Upload failed");
      const data = await res.json();
      summaryBox.value = data.extracted_text || "No readable text found in PDF.";
    } catch (err) {
      summaryBox.value = `Could not parse PDF (${err.message}). You can paste text manually.`;
    }
  });
}

function initSampleProfileLoader() {
  document.getElementById("btn-load-demo").addEventListener("click", () => {
    document.getElementById("full_name").value = "Deepu MN";
    document.getElementById("location").value = "Bengaluru, India";
    document.getElementById("current_role").value = "B.Tech AI & ML (3rd Year)";
    document.getElementById("experience_level").value = "Student / Fresher";
    document.getElementById("target_role").value = "AI Space & Autonomous Systems Engineer";
    document.getElementById("timeline_weeks").value = "12";
    state.skills = ["Python", "PyTorch", "Computer Vision", "FastAPI", "Orbital Mechanics", "Docker"];
    renderSkillChips();
    document.getElementById("resume_summary").value =
      "Developed an Autonomous Driving Perception & Near-Miss Risk Engine in Python/Streamlit, trained fcn_resnet50 flood segmentation on Sen1Floods11 satellite data, and built multi-agent FastAPI mission-control prototypes.";
    runCareerSynthesis();
  });
}

function initFormSubmit() {
  document.getElementById("career-form").addEventListener("submit", (e) => {
    e.preventDefault();
    runCareerSynthesis();
  });
}

function animateAgentSteps(running) {
  const steps = document.querySelectorAll(".agent-step");
  steps.forEach((step) => {
    step.classList.remove("done", "running");
    if (running) {
      step.classList.add("running");
      step.querySelector("span").textContent = "Processing domain signals...";
    }
  });
}

async function runCareerSynthesis() {
  const btn = document.getElementById("btn-run-agents");
  btn.disabled = true;
  animateAgentSteps(true);

  const payload = {
    full_name: document.getElementById("full_name").value.trim(),
    location: document.getElementById("location").value.trim(),
    current_role: document.getElementById("current_role").value.trim(),
    experience_level: document.getElementById("experience_level").value,
    target_role: document.getElementById("target_role").value.trim(),
    timeline_weeks: parseInt(document.getElementById("timeline_weeks").value, 10),
    skills: state.skills,
    resume_summary: document.getElementById("resume_summary").value.trim(),
  };

  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    state.latestData = data;
    renderDashboard(data);
  } catch (err) {
    console.error(err);
    alert("Backend connection failed. Ensure Uvicorn is running on port 8000.");
  } finally {
    btn.disabled = false;
  }
}

function renderDashboard(data) {
  // KPIs
  document.getElementById("kpi-score").textContent = data.readiness_score;
  document.getElementById("kpi-mode-badge").textContent = data.mode;
  if (data.recommended_roles && data.recommended_roles.length > 0) {
    const top = data.recommended_roles[0];
    document.getElementById("kpi-salary").textContent = top.salary_range_inr;
    document.getElementById("kpi-global-salary").textContent = `Global: ${top.salary_range_global}`;
    document.getElementById("kpi-demand").textContent = top.demand_trend;
    document.getElementById("kpi-top-role").textContent = top.title;
  }

  // Verdict
  document.getElementById("executive-verdict").textContent = data.executive_verdict;

  // Agent Logs
  const stepEls = document.querySelectorAll(".agent-step");
  stepEls.forEach((el, i) => {
    el.classList.remove("running");
    el.classList.add("done");
    const log = data.agent_logs[i];
    if (log) {
      el.querySelector("span").textContent = `${log.summary} (${log.latency_ms}ms)`;
    }
  });

  // Strengths & Gaps
  const sList = document.getElementById("strengths-list");
  sList.innerHTML = data.strengths.map((s) => `<li>${escapeHtml(s)}</li>`).join("");

  const gList = document.getElementById("gaps-list");
  gList.innerHTML = data.critical_gaps.map((g) => `<li>${escapeHtml(g)}</li>`).join("");

  // Radar Chart
  renderRadarChart(data.skill_radar);

  // Roles Grid
  const rolesGrid = document.getElementById("roles-grid");
  rolesGrid.innerHTML = data.recommended_roles
    .map(
      (r) => `
      <div class="role-card">
        <div class="role-top">
          <h3>${escapeHtml(r.title)}</h3>
          <span class="role-fit">${r.fit_score}% Fit</span>
        </div>
        <div class="salary-box">
          <div><strong>India Band:</strong> ${escapeHtml(r.salary_range_inr)}</div>
          <div><strong>Global Band:</strong> ${escapeHtml(r.salary_range_global)}</div>
          <div style="color: var(--accent-emerald); margin-top:4px;"><strong>Market Trend:</strong> ${escapeHtml(r.demand_trend)}</div>
        </div>
        <p style="font-size:0.84rem; color: var(--text-secondary);">
          <strong>Hiring Differentiator:</strong> ${escapeHtml(r.key_differentiator)}
        </p>
      </div>`
    )
    .join("");

  // Roadmap Timeline
  const roadmapEl = document.getElementById("roadmap-timeline");
  roadmapEl.innerHTML = data.roadmap
    .map(
      (sp) => `
      <div class="sprint-card">
        <div class="sprint-header">
          <h3>${escapeHtml(sp.phase)}</h3>
          <span class="tag tag-emerald">${escapeHtml(sp.duration)}</span>
        </div>
        <p style="font-size:0.86rem; color: var(--text-secondary);">${escapeHtml(sp.focus_theme)}</p>
        <div class="sprint-deliverable">
          <strong>🎯 Milestone Deliverable:</strong> ${escapeHtml(sp.deliverable)}
        </div>
        <ul class="sprint-actions">
          ${sp.action_items.map((a) => `<li>${escapeHtml(a)}</li>`).join("")}
        </ul>
        <div class="tool-pills">
          ${sp.tools.map((t) => `<span class="tag">${escapeHtml(t)}</span>`).join("")}
        </div>
      </div>`
    )
    .join("");

  // Resume Upgrades
  const bulletsEl = document.getElementById("resume-bullets-list");
  bulletsEl.innerHTML = data.resume_upgrades.map((b) => `<li>• ${escapeHtml(b)}</li>`).join("");

  // Interview Questions
  const qEl = document.getElementById("interview-questions-list");
  qEl.innerHTML = data.interview_questions
    .map(
      (q) => `
      <div class="q-card">
        <div class="q-meta">
          <span>${escapeHtml(q.category)}</span>
          <span>${escapeHtml(q.difficulty)}</span>
        </div>
        <div><strong>Q:</strong> ${escapeHtml(q.question)}</div>
        <div class="q-signal"><strong>Hiring Signal:</strong> ${escapeHtml(q.ideal_signal)}</div>
      </div>`
    )
    .join("");
}

function renderRadarChart(axes) {
  const ctx = document.getElementById("skillRadarChart").getContext("2d");
  if (state.radarChart) {
    state.radarChart.destroy();
  }

  state.radarChart = new Chart(ctx, {
    type: "radar",
    data: {
      labels: axes.map((a) => a.axis),
      datasets: [
        {
          label: "Current Profile",
          data: axes.map((a) => a.current_score),
          backgroundColor: "rgba(56, 189, 248, 0.22)",
          borderColor: "#38bdf8",
          pointBackgroundColor: "#38bdf8",
          borderWidth: 2,
        },
        {
          label: "Target Hiring Bar",
          data: axes.map((a) => a.target_score),
          backgroundColor: "rgba(129, 140, 248, 0.12)",
          borderColor: "#818cf8",
          pointBackgroundColor: "#818cf8",
          borderDash: [5, 5],
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          min: 0,
          max: 100,
          ticks: { display: false },
          grid: { color: "rgba(148, 163, 184, 0.16)" },
          angleLines: { color: "rgba(148, 163, 184, 0.16)" },
          pointLabels: {
            color: "#cbd5e1",
            font: { size: 11, family: "Inter" },
          },
        },
      },
      plugins: {
        legend: {
          labels: { color: "#e2e8f0", font: { size: 12 } },
        },
      },
    },
  });
}

function initCoachChat() {
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");
  const feed = document.getElementById("chat-messages");
  const badge = document.getElementById("chat-badge");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    appendChatMsg("user", text);
    state.chatHistory.push({ role: "user", content: text });
    input.value = "";

    try {
      const res = await fetch("/api/coach/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          target_role: document.getElementById("target_role").value.trim(),
          skills: state.skills,
          message: text,
          history: state.chatHistory,
        }),
      });
      const data = await res.json();
      badge.textContent = data.feedback_badge;
      const combined = `${data.reply}<br><br><em>${escapeHtml(data.follow_up_prompt)}</em>`;
      appendChatMsg("ai", combined, true);
      state.chatHistory.push({ role: "assistant", content: data.reply });
    } catch {
      appendChatMsg("ai", "Error reaching Interview Coach endpoint.");
    }
  });

  function appendChatMsg(sender, content, isHtml = false) {
    const div = document.createElement("div");
    div.className = `msg ${sender === "user" ? "msg-user" : "msg-ai"}`;
    if (isHtml) {
      div.innerHTML = `<strong>Coach:</strong> ${content}`;
    } else {
      div.textContent = content;
    }
    feed.appendChild(div);
    feed.scrollTop = feed.scrollHeight;
  }
}

function initCopyBullets() {
  document.getElementById("btn-copy-bullets").addEventListener("click", () => {
    if (!state.latestData) return;
    const text = state.latestData.resume_upgrades.map((b) => `• ${b}`).join("\n");
    navigator.clipboard.writeText(text);
    const btn = document.getElementById("btn-copy-bullets");
    btn.textContent = "Copied!";
    setTimeout(() => (btn.textContent = "Copy All"), 1500);
  });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
