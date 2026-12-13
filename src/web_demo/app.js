const state = { branch: "disease", file: null, dataUrl: null, models: [] };
const modelList = document.querySelector("#model-list");
const imageInput = document.querySelector("#image-file");
const runButton = document.querySelector("#run-button");
const dropzone = document.querySelector("#dropzone");
const resultsSection = document.querySelector("#results-section");
const resultsGrid = document.querySelector("#results-grid");
const toast = document.querySelector("#toast");
let toastTimer;

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3800);
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[character]);
}

function currentModels() {
  return state.models.filter((model) => model.branch === state.branch && model.available);
}

function renderModels() {
  const models = currentModels();
  document.querySelector("#model-count").textContent = `(${models.length})`;
  modelList.innerHTML = models.map((model) => `
    <label class="model-card">
      <input type="checkbox" value="${escapeHtml(model.id)}" checked />
      <span class="model-card-copy">
        <span class="model-title">${escapeHtml(model.label)}</span>
        <span class="model-subtitle">${escapeHtml(model.model)} · ${escapeHtml(model.source)}</span>
        <span class="model-metric">${escapeHtml(model.metric)}</span>
        ${model.metric_note ? `<span class="model-warn">${escapeHtml(model.metric_note)}</span>` : ""}
      </span>
    </label>`).join("");
}

function setBranch(branch) {
  state.branch = branch;
  document.querySelectorAll(".branch-tab").forEach((button) => {
    const selected = button.dataset.branch === branch;
    button.classList.toggle("active", selected);
    button.setAttribute("aria-selected", String(selected));
  });
  resultsSection.classList.add("hidden");
  renderModels();
}

function setImage(file) {
  if (!file) return;
  if (!/^image\/(jpeg|png|webp)$/.test(file.type)) {
    showToast("Chọn ảnh JPG, PNG hoặc WEBP.");
    return;
  }
  if (file.size > 16 * 1024 * 1024) {
    showToast("Ảnh vượt quá giới hạn 16 MB.");
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    state.file = file;
    state.dataUrl = reader.result;
    document.querySelector("#preview-image").src = state.dataUrl;
    document.querySelector("#file-name").textContent = file.name;
    document.querySelector("#dropzone").classList.add("hidden");
    document.querySelector("#image-preview").classList.remove("hidden");
    runButton.disabled = false;
  };
  reader.onerror = () => showToast("Không đọc được tệp ảnh.");
  reader.readAsDataURL(file);
}

function clearImage() {
  state.file = null;
  state.dataUrl = null;
  imageInput.value = "";
  document.querySelector("#preview-image").removeAttribute("src");
  document.querySelector("#image-preview").classList.add("hidden");
  document.querySelector("#dropzone").classList.remove("hidden");
  runButton.disabled = true;
}

function renderResults(payload) {
  resultsGrid.innerHTML = payload.results.map((result) => {
    const detections = result.detections || [];
    const detectionHtml = detections.length
      ? `<div class="detection-list">${detections.map((item) => `
          <div class="detection-row"><span>${escapeHtml(item.label)}</span><span class="detection-score">${(item.confidence * 100).toFixed(1)}%</span></div>`).join("")}</div>`
      : "";
    const status = detections.length
      ? `<div class="result-status">Phát hiện ${detections.length} vùng được model đánh dấu</div>${detectionHtml}`
      : `<div class="result-status none">Không có box vượt ngưỡng đã chọn</div>`;
    return `<article class="result-card">
      <div class="result-image"><img src="${result.annotated_image}" alt="Ảnh suy luận bởi ${escapeHtml(result.label)}" /></div>
      <div class="result-body">
        <div class="result-title-row"><div><div class="result-title">${escapeHtml(result.label)}</div><div class="result-model">${escapeHtml(result.model)}</div></div><span class="result-time">${result.elapsed_ms} ms</span></div>
        ${status}
        <div class="result-metric">${escapeHtml(result.metric)}</div>
        <div class="result-note">${escapeHtml(result.metric_note)}</div>
      </div>
    </article>`;
  }).join("");
  resultsSection.classList.remove("hidden");
  resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
}

async function infer() {
  const selected = [...modelList.querySelectorAll('input[type="checkbox"]:checked')].map((input) => input.value);
  if (!state.dataUrl) return showToast("Tải ảnh lên trước khi phân tích.");
  if (!selected.length) return showToast("Chọn ít nhất một model trong nhánh này.");

  runButton.disabled = true;
  runButton.classList.add("loading");
  runButton.querySelector("span:first-child").textContent = `Đang chạy ${selected.length} model…`;
  resultsSection.classList.remove("hidden");
  resultsGrid.innerHTML = `<div class="result-card result-body">Đang nạp checkpoint và suy luận tuần tự trên CPU…</div>`;
  try {
    const response = await fetch("/api/infer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        image: state.dataUrl,
        model_ids: selected,
        branch: state.branch,
        confidence: Number(document.querySelector("#confidence").value) / 100
      })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Inference thất bại.");
    renderResults(result);
  } catch (error) {
    resultsGrid.innerHTML = "";
    resultsSection.classList.add("hidden");
    showToast(error.message || "Không thể kết nối backend local.");
  } finally {
    runButton.disabled = !state.file;
    runButton.classList.remove("loading");
    runButton.querySelector("span:first-child").textContent = "Phân tích ảnh";
  }
}

async function initialize() {
  try {
    const response = await fetch("/api/models");
    const data = await response.json();
    state.models = data.models || [];
    renderModels();
    const unavailable = state.models.filter((model) => !model.available);
    if (unavailable.length) showToast(`${unavailable.length} checkpoint không có trong bản checkout này.`);
  } catch {
    showToast("Không đọc được danh sách model.");
  }
}

document.querySelectorAll(".branch-tab").forEach((button) => button.addEventListener("click", () => setBranch(button.dataset.branch)));
imageInput.addEventListener("change", (event) => setImage(event.target.files[0]));
document.querySelector("#remove-image").addEventListener("click", clearImage);
runButton.addEventListener("click", infer);
document.querySelector("#confidence").addEventListener("input", (event) => {
  document.querySelector("#confidence-value").value = `${event.target.value}%`;
});
for (const eventName of ["dragenter", "dragover"]) {
  dropzone.addEventListener(eventName, (event) => { event.preventDefault(); dropzone.classList.add("dragging"); });
}
for (const eventName of ["dragleave", "drop"]) {
  dropzone.addEventListener(eventName, (event) => { event.preventDefault(); dropzone.classList.remove("dragging"); });
}
dropzone.addEventListener("drop", (event) => setImage(event.dataTransfer.files[0]));
initialize();
