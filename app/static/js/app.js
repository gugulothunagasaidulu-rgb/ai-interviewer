const state = { candidateId: null, resumeId: null, interviewId: null, profile: null, mode: "text", total: 9 };

function showScreen(id) {
  document.querySelectorAll(".screen").forEach(el => el.classList.remove("active"));
  document.getElementById(id).classList.add("active");
  window.scrollTo(0, 0);
}

function showPanel(name) {
  document.querySelectorAll(".setup-panel").forEach(el => el.classList.remove("active"));
  document.getElementById(`${name}Panel`).classList.add("active");
  const order = ["details", "resume", "review", "mode"];
  const activeIndex = order.indexOf(name);
  document.querySelectorAll(".step").forEach((el, index) => {
    el.classList.toggle("active", index === activeIndex);
    el.classList.toggle("complete", index < activeIndex);
  });
}

async function api(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || "Something went wrong");
  return data;
}

function toast(message) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.classList.add("show");
  setTimeout(() => el.classList.remove("show"), 2600);
}

document.getElementById("startButton").addEventListener("click", () => {
  showScreen("setupScreen");
  showPanel("details");
});
document.getElementById("brandButton").addEventListener("click", () => showScreen("welcomeScreen"));

document.getElementById("detailsForm").addEventListener("submit", async event => {
  event.preventDefault();
  const name = document.getElementById("candidateName").value.trim();
  const role = document.getElementById("targetRole").value.trim();
  document.getElementById("nameError").textContent = name ? "" : "Please enter a display name.";
  document.getElementById("roleError").textContent = role ? "" : "Please enter a target role.";
  if (!name || !role) return;
  try {
    const candidate = await api("/api/candidates", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({name, target_role: role})
    });
    state.candidateId = candidate.id;
    showPanel("resume");
  } catch (error) {
    toast(error.message);
  }
});

document.querySelectorAll("[data-back]").forEach(button => {
  button.addEventListener("click", () => showPanel(button.dataset.back));
});

const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("resumeFile");

function setSelectedFile(file) {
  if (!file) return;
  document.getElementById("fileName").textContent = file.name;
  document.getElementById("fileSize").textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB`;
  document.getElementById("fileRow").classList.remove("hidden");
  dropzone.classList.add("hidden");
}

fileInput.addEventListener("change", () => setSelectedFile(fileInput.files[0]));
["dragenter", "dragover"].forEach(name => dropzone.addEventListener(name, event => {
  event.preventDefault();
  dropzone.classList.add("drag");
}));
["dragleave", "drop"].forEach(name => dropzone.addEventListener(name, event => {
  event.preventDefault();
  dropzone.classList.remove("drag");
}));
dropzone.addEventListener("drop", event => {
  if (event.dataTransfer.files[0]) {
    const transfer = new DataTransfer();
    transfer.items.add(event.dataTransfer.files[0]);
    fileInput.files = transfer.files;
    setSelectedFile(event.dataTransfer.files[0]);
  }
});
document.getElementById("removeFile").addEventListener("click", () => {
  fileInput.value = "";
  document.getElementById("fileRow").classList.add("hidden");
  dropzone.classList.remove("hidden");
});

document.getElementById("uploadButton").addEventListener("click", async () => {
  const file = fileInput.files[0];
  const consent = document.getElementById("consentCheck").checked;
  document.getElementById("resumeError").textContent = "";
  if (!file) {
    document.getElementById("resumeError").textContent = "Please select a PDF resume.";
    return;
  }
  if (!consent) {
    document.getElementById("resumeError").textContent = "Consent is required before AI processing.";
    return;
  }
  const button = document.getElementById("uploadButton");
  button.disabled = true;
  button.textContent = "Analyzing...";
  try {
    const form = new FormData();
    form.append("candidate_id", state.candidateId);
    form.append("file", file);
    const data = await api("/api/resumes/upload", {method: "POST", body: form});
    state.resumeId = data.id;
    state.profile = data.profile;
    renderProfile(data.profile);
    showPanel("review");
  } catch (error) {
    document.getElementById("resumeError").textContent = error.message;
  } finally {
    button.disabled = false;
    button.innerHTML = 'Analyze Resume <span>→</span>';
  }
});

function renderProfile(profile) {
  document.getElementById("profileSummary").value = profile.summary || "";
  document.getElementById("profileSkills").value = (profile.skills || []).join(", ");
  document.getElementById("skillsTags").innerHTML = (profile.skills || []).map(skill => `<span class="tag">${escapeHtml(skill)}</span>`).join("");
  document.getElementById("projectList").innerHTML = (profile.projects || []).length
    ? profile.projects.map(project => `<div>• ${escapeHtml(project.name || "Project")}</div>`).join("")
    : "<div>None extracted</div>";
  document.getElementById("unclearList").innerHTML = (profile.unclear_items || []).length
    ? profile.unclear_items.map(item => `<div>• ${escapeHtml(item)}</div>`).join("")
    : "<div>None identified</div>";
}

document.getElementById("profileSkills").addEventListener("input", event => {
  const skills = event.target.value.split(",").map(v => v.trim()).filter(Boolean);
  document.getElementById("skillsTags").innerHTML = skills.map(skill => `<span class="tag">${escapeHtml(skill)}</span>`).join("");
});

document.getElementById("reviewContinue").addEventListener("click", async () => {
  if (!state.profile) return;
  const profile = {...state.profile};
  profile.summary = document.getElementById("profileSummary").value.trim();
  profile.skills = document.getElementById("profileSkills").value.split(",").map(v => v.trim()).filter(Boolean);
  try {
    await api(`/api/resumes/${state.resumeId}`, {
      method: "PATCH",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(profile)
    });
    state.profile = profile;
    showPanel("mode");
  } catch (error) {
    toast(error.message);
  }
});

document.querySelectorAll(".mode-card").forEach(card => card.addEventListener("click", () => {
  document.querySelectorAll(".mode-card").forEach(item => item.classList.remove("selected"));
  card.classList.add("selected");
  state.mode = card.dataset.mode;
  document.getElementById("modeNote").textContent = state.mode === "video"
    ? "Camera and microphone permissions will be requested only if the provider is configured."
    : "Text mode is available even if video services are unavailable.";
}));

document.getElementById("beginButton").addEventListener("click", async () => {
  try {
    const interview = await api("/api/interviews", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({candidate_id: state.candidateId, resume_id: state.resumeId, mode: state.mode})
    });
    state.interviewId = interview.id;
    await startInterview();
  } catch (error) {
    toast(error.message);
  }
});

async function startInterview() {
  showScreen("interviewScreen");
  document.getElementById("chatArea").innerHTML = "";
  document.getElementById("videoArea").classList.toggle("hidden", state.mode !== "video");
  if (state.mode === "video") {
    document.getElementById("switchText").hidden = false;
    try {
      const avatar = await api("/api/avatar/session", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({interview_id: state.interviewId})
      });
      document.getElementById("captionText").textContent = avatar.configured ? "Avatar connected" : "Avatar unavailable · text fallback";
    } catch (_) {
      document.getElementById("captionText").textContent = "Avatar unavailable · text fallback";
    }
  } else {
    document.getElementById("switchText").hidden = true;
  }
  try {
    const data = await api(`/api/interviews/${state.interviewId}/start`, {method: "POST"});
    state.total = data.progress.total;
    state.questionId = data.question_id;
    addMessage("interviewer", data.text);
    updateProgress(data.progress);
  } catch (error) {
    toast(error.message);
  }
}

document.getElementById("switchText").addEventListener("click", () => {
  state.mode = "text";
  document.getElementById("videoArea").classList.add("hidden");
  document.getElementById("switchText").hidden = true;
  document.getElementById("captionText").textContent = "";
  toast("Continuing in text mode");
});

document.getElementById("submitAnswer").addEventListener("click", submitAnswer);
document.getElementById("answerText").addEventListener("keydown", event => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") submitAnswer();
});

async function submitAnswer() {
  const textarea = document.getElementById("answerText");
  const answer = textarea.value.trim();
  if (!answer) {
    document.getElementById("answerError").textContent = "Please enter an answer.";
    return;
  }
  const button = document.getElementById("submitAnswer");
  button.disabled = true;
  document.getElementById("answerError").textContent = "";
  try {
    addMessage("candidate", answer);
    textarea.value = "";
    const data = await api(`/api/interviews/${state.interviewId}/answers`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question_id: state.questionId, answer_text: answer})
    });
    const feedback = data.feedback.improvements[0] || "Keep your answer clear and specific.";
    addMessage("interviewer", `Feedback: ${feedback}`);
    updateProgress(data.progress);
    if (data.next_question) {
      state.questionId = data.next_question.question_id;
      addMessage("interviewer", data.next_question.text);
    } else {
      await finishInterview(false);
    }
  } catch (error) {
    document.getElementById("answerError").textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

function addMessage(type, text) {
  const chat = document.getElementById("chatArea");
  const row = document.createElement("div");
  row.className = `message ${type}`;
  row.innerHTML = `<div class="message-content">${escapeHtml(text)}</div>`;
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
}

function updateProgress(progress) {
  document.getElementById("progressText").textContent = `Question ${progress.current} of ${progress.total}`;
  const percent = Math.round(progress.current / progress.total * 100);
  document.getElementById("progressPercent").textContent = `${percent}%`;
  document.getElementById("circularProgress").style.background =
    `conic-gradient(var(--purple) ${percent}%, #edeef2 ${percent}% )`;
}

document.getElementById("endButton").addEventListener("click", () => finishInterview(true));

async function finishInterview(incomplete) {
  showScreen("processingScreen");
  try {
    if (incomplete) {
      await api(`/api/interviews/${state.interviewId}/end`, {method: "POST"});
    }
    await new Promise(resolve => setTimeout(resolve, 500));
    const report = await api(`/api/interviews/${state.interviewId}/report`);
    renderReport(report);
  } catch (error) {
    showScreen("interviewScreen");
    toast(error.message);
  }
}

function renderReport(report) {
  showScreen("reportScreen");
  document.getElementById("reportStatus").textContent = report.status === "incomplete" ? "INCOMPLETE INTERVIEW" : "COMPLETED INTERVIEW";
  document.getElementById("overallScore").textContent = report.overall_score;
  document.getElementById("scoreBand").textContent = band(report.overall_score);
  document.getElementById("reportSummary").textContent = report.summary;
  document.getElementById("categoryScores").innerHTML = Object.entries(report.category_scores).map(([label, value]) =>
    `<div class="category-item"><div><b>${escapeHtml(label)}</b><span>${value.answer_count} answer${value.answer_count === 1 ? "" : "s"}</span></div><strong>${value.score === null ? "N/A" : value.score}</strong></div>`
  ).join("");
  document.getElementById("recommendations").innerHTML = report.recommendations.length
    ? report.recommendations.map(item => `<div class="recommendation">• ${escapeHtml(item)}</div>`).join("")
    : '<div class="recommendation">Continue practicing and provide more detail in your answers.</div>';
  document.getElementById("evaluations").innerHTML = report.evaluations.map((item, index) =>
    `<div class="evaluation-item"><div><b>${index + 1}. ${escapeHtml(item.category)}</b><p>${escapeHtml(item.answer)}</p></div><b>${item.score}</b></div>`
  ).join("") || '<div class="evaluation-item"><div>No answers were submitted.</div></div>';
}

function band(score) {
  if (score >= 85) return "Strong practice performance";
  if (score >= 70) return "Good foundation";
  if (score >= 50) return "Developing";
  return "Needs focused preparation";
}

document.getElementById("restartButton").addEventListener("click", () => {
  state.candidateId = null;
  state.resumeId = null;
  state.interviewId = null;
  state.profile = null;
  document.getElementById("detailsForm").reset();
  showScreen("welcomeScreen");
});

document.getElementById("historyButton").addEventListener("click", async () => {
  document.getElementById("historyModal").classList.remove("hidden");
  try {
    const rows = await api("/api/interviews");
    document.getElementById("historyList").innerHTML = rows.length ? rows.map(row =>
      `<div class="history-row"><div><b>${escapeHtml(row.target_role)}</b><small>${escapeHtml(row.candidate_name)} · ${row.mode} · ${row.status}</small></div><strong>${row.overall_score === null ? "—" : row.overall_score}</strong></div>`
    ).join("") : '<p class="muted">No interviews yet.</p>';
  } catch (error) {
    document.getElementById("historyList").innerHTML = `<p>${escapeHtml(error.message)}</p>`;
  }
});
document.getElementById("closeHistory").addEventListener("click", () => document.getElementById("historyModal").classList.add("hidden"));
document.getElementById("historyModal").addEventListener("click", event => {
  if (event.target.id === "historyModal") event.target.classList.add("hidden");
});

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
  })[char]);
}
