"use strict";

// Aucun résultat simulé dans cette interface : seule /api/inspect fournit les résultats.
const $ = (id) => document.getElementById(id);
const MAX_BYTES = 12 * 1024 * 1024;
let selectedFile = null;
let previewURL = null;
let latestResult = null;
let health = null;
let busy = false;
let selectionVersion = 0;
let checkingHealth = false;

function showError(message) {
  $("error-banner").textContent = message;
  $("error-banner").hidden = false;
}
function clearError() { $("error-banner").hidden = true; }
function setStatus(message, kind) {
  $("backend-status").textContent = message;
  $("backend-status").className = `status-chip ${kind}`;
}
function updateControls() {
  $("analyze-button").disabled = busy || !selectedFile || !health?.model_loaded;
  $("file-input").disabled = busy;
  $("remove-button").disabled = busy;
  $("confidence").disabled = busy;
  $("export-button").disabled = busy || !latestResult;
  $("drop-zone").setAttribute("aria-disabled", String(busy));
  $("button-label").textContent = busy ? "Analyse en cours…" : "Lancer l'analyse";
  $("button-icon").textContent = busy ? "…" : "↗";
  $("image-stage").setAttribute("aria-busy", String(busy));
  $("loading-overlay").hidden = !busy;
  $("action-hint").textContent = busy ? "Prédiction réelle en cours sur cet ordinateur."
    : !health ? "Serveur inaccessible. Démarrez le serveur, puis actualisez son état."
    : !health.model_loaded ? "Ajoutez un modèle, puis redémarrez le serveur."
    : !selectedFile ? "Choisissez une image pour démarrer."
    : "Prêt pour une analyse indicative.";
}

async function refreshHealth() {
  if (checkingHealth || busy) return;
  checkingHealth = true;
  try {
    const response = await fetch("/api/health", { cache: "no-store", signal: AbortSignal.timeout(6000) });
    if (!response.ok) throw new Error("État indisponible");
    const data = await response.json();
    if (data.backend !== "online" || typeof data.model_loaded !== "boolean") throw new Error("Réponse serveur invalide");
    health = data;
    setStatus(data.model_loaded ? "Serveur connecté · modèle chargé" : "Serveur connecté · modèle absent", data.model_loaded ? "ready" : "warning");
    $("model-name").textContent = data.model || "Aucun poids chargé";
    $("class-count").textContent = String(Object.keys(data.classes).length);
    $("rule-state").textContent = data.rule_active ? "Active · examen humain requis" : "Désactivée";
    $("model-hash").textContent = data.model_sha256 || "Indisponible";
    $("class-list").textContent = Object.entries(data.classes).map(([id, name]) => `${id} : ${name}`).join(" · ") || "Aucune classe disponible.";
    $("model-description").textContent = data.diagnostic || (data.model_kind === "general"
      ? "Ce détecteur reconnaît des objets généraux. Il n'est pas entraîné pour repérer les défauts de fabrication."
      : "Les classes ci-dessous sont lues dans le modèle personnalisé. Leur pertinence et les performances restent à valider sur vos produits.");
    $("limitation-text").textContent = data.model_kind === "general"
      ? "Analyse indicative — modèle non entraîné pour les défauts industriels."
      : "Les détections et leurs scores ne constituent pas un verdict de conformité.";
    $("model-warnings").replaceChildren(...data.warnings.map((message) => {
      const p = document.createElement("p"); p.textContent = message; return p;
    }));
  } catch {
    health = null;
    setStatus("Serveur inaccessible", "offline");
    $("model-description").textContent = "Connexion impossible. Vérifiez que le serveur Python est démarré et que cette page est ouverte à l'adresse http://127.0.0.1:8000.";
    $("model-name").textContent = "État inconnu";
    $("class-count").textContent = "—";
    $("rule-state").textContent = "État inconnu";
    $("model-hash").textContent = "État inconnu";
    $("class-list").textContent = "Le serveur ne répond pas.";
    $("model-warnings").replaceChildren();
  } finally {
    checkingHealth = false;
    updateControls();
  }
}

function resetResults(message = "Aucune analyse effectuée pour cette sélection.") {
  latestResult = null;
  $("results-content").hidden = true;
  $("results-empty").hidden = false;
  $("results-empty").textContent = message;
  $("result-caption").textContent = "Les résultats s'afficheront après l'inférence.";
  $("detections-body").replaceChildren();
  $("download-image").hidden = true;
  $("download-image").removeAttribute("href");
  $("annotated-tab").disabled = true;
  showView("original");
}

function showView(view) {
  const annotated = view === "annotated" && latestResult;
  $("original-tab").setAttribute("aria-pressed", String(!annotated));
  $("annotated-tab").setAttribute("aria-pressed", String(Boolean(annotated)));
  const src = annotated ? latestResult.annotated_image : previewURL;
  $("inspection-image").hidden = !src;
  $("image-placeholder").hidden = Boolean(src);
  if (src) $("inspection-image").src = src;
  else $("inspection-image").removeAttribute("src");
  $("inspection-image").alt = annotated ? "Image analysée avec les boîtes réellement retournées par le modèle" : "Aperçu de l'image sélectionnée";
}

function removeSelection() {
  if (busy) return;
  selectionVersion += 1;
  selectedFile = null;
  if (previewURL) URL.revokeObjectURL(previewURL);
  previewURL = null;
  $("file-input").value = "";
  $("file-info").hidden = true;
  $("image-meta").textContent = "Aucune image sélectionnée";
  resetResults();
  clearError();
  updateControls();
}

function selectFile(file) {
  if (busy || !file) return;
  removeSelection();
  if (file.size > MAX_BYTES) return showError("Cette image dépasse 12 Mio. Réduisez sa taille avant de l'importer.");
  if (file.size === 0) return showError("Le fichier sélectionné est vide.");
  if (!/\.(jpe?g|png|webp)$/i.test(file.name) && !["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
    return showError("Choisissez une image JPG, PNG ou WEBP.");
  }
  const version = selectionVersion;
  const objectURL = URL.createObjectURL(file);
  const probe = new Image();
  probe.onload = () => {
    if (version !== selectionVersion) return URL.revokeObjectURL(objectURL);
    if (probe.naturalWidth * probe.naturalHeight > 20000000) {
      URL.revokeObjectURL(objectURL);
      return showError("Cette image dépasse 20 mégapixels. Réduisez ses dimensions.");
    }
    selectedFile = file;
    previewURL = objectURL;
    $("file-info").hidden = false;
    $("file-name").textContent = file.name;
    $("file-size").textContent = `${(file.size / 1024 / 1024).toLocaleString("fr-FR", { maximumFractionDigits: 2 })} Mio`;
    $("image-meta").textContent = `${probe.naturalWidth} × ${probe.naturalHeight} px · aperçu original`;
    showView("original");
    updateControls();
  };
  probe.onerror = () => {
    URL.revokeObjectURL(objectURL);
    if (version === selectionVersion) showError("Impossible de lire cette image. Le fichier peut être corrompu.");
  };
  probe.src = objectURL;
}

function renderResult(result) {
  latestResult = result;
  $("results-empty").hidden = true;
  $("results-content").hidden = false;
  $("result-caption").textContent = `${result.filename} · seuil appliqué : ${Math.round(result.confidence_threshold * 100)} %`;
  $("detection-count").textContent = String(result.detection_count);
  $("result-dimensions").textContent = `${result.image_width} × ${result.image_height} px`;
  $("result-model").textContent = result.model;
  $("result-time").textContent = `${(result.processing_ms / 1000).toLocaleString("fr-FR", { maximumFractionDigits: 2 })} s`;
  $("verdict-text").textContent = result.decision.message;
  $("signal-text").textContent = result.decision.signal_message;
  $("no-detections").hidden = result.detection_count !== 0;
  $("detections-wrap").hidden = result.detection_count === 0;
  const rows = result.detections.map((detection, i) => {
    const row = document.createElement("tr");
    const values = [`#${i + 1}`, detection.class_name,
      `${(detection.confidence * 100).toLocaleString("fr-FR", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`,
      detection.box_xyxy.map((v) => v.toFixed(1)).join(", ")];
    values.forEach((value, column) => {
      const cell = document.createElement("td");
      cell.textContent = value; // Pas d'innerHTML avec un nom de fichier ou une classe.
      if (column === 2) cell.className = "confidence-cell";
      row.appendChild(cell);
    });
    return row;
  });
  $("detections-body").replaceChildren(...rows);
  $("annotated-tab").disabled = false;
  $("download-image").href = result.annotated_image;
  $("download-image").download = `inspection-${result.inspection_id}.jpg`;
  $("download-image").hidden = false;
  $("image-meta").textContent = `${result.image_width} × ${result.image_height} px · orientation corrigée à l'analyse`;
  showView("annotated");
}

async function analyze() {
  if (busy || !selectedFile || !health?.model_loaded) return;
  clearError();
  resetResults("Analyse en cours…");
  busy = true;
  updateControls();
  const form = new FormData();
  form.append("file", selectedFile);
  form.append("confidence", String(Number($("confidence").value) / 100));
  try {
    const response = await fetch("/api/inspect", { method: "POST", body: form, signal: AbortSignal.timeout(180000) });
    let result;
    try { result = await response.json(); } catch { throw new Error("Réponse du serveur illisible. Consultez le terminal."); }
    if (!response.ok) throw new Error(typeof result.detail === "string" ? result.detail : `Erreur du serveur (${response.status}).`);
    if (!Array.isArray(result.detections) || !result.decision || result.detection_count !== result.detections.length ||
        typeof result.annotated_image !== "string" || !result.annotated_image.startsWith("data:image/jpeg;base64,")) {
      throw new Error("Réponse d'analyse incomplète. Aucun résultat ne sera affiché.");
    }
    renderResult(result);
  } catch (error) {
    resetResults("L'analyse n'a pas abouti. Aucun résultat n'est disponible.");
    showError(error.name === "TimeoutError" || error.name === "AbortError"
      ? "Le délai de 3 minutes est dépassé. Le serveur peut encore terminer le calcul. Attendez puis vérifiez son état."
      : error instanceof TypeError ? "Connexion au serveur interrompue. Vérifiez le terminal et réessayez."
      : error.message);
  } finally {
    busy = false;
    updateControls();
    await refreshHealth();
  }
}

$("file-input").addEventListener("change", (event) => selectFile(event.target.files[0]));
$("remove-button").addEventListener("click", removeSelection);
$("analyze-button").addEventListener("click", analyze);
$("refresh-status").addEventListener("click", refreshHealth);
$("confidence").addEventListener("input", () => {
  $("confidence-value").textContent = `${$("confidence").value} %`;
  if (latestResult) resetResults("Seuil modifié : relancez l'analyse pour obtenir de nouveaux résultats.");
  updateControls();
});
$("original-tab").addEventListener("click", () => showView("original"));
$("annotated-tab").addEventListener("click", () => showView("annotated"));
for (const event of ["dragenter", "dragover"]) $("drop-zone").addEventListener(event, (e) => {
  e.preventDefault();
  if (!busy) $("drop-zone").classList.add("dragover");
});
for (const event of ["dragleave", "drop"]) $("drop-zone").addEventListener(event, (e) => {
  e.preventDefault();
  $("drop-zone").classList.remove("dragover");
});
$("drop-zone").addEventListener("drop", (e) => {
  if (busy) return;
  if (e.dataTransfer.files.length !== 1) return showError("Déposez une seule image à la fois.");
  selectFile(e.dataTransfer.files[0]);
});
window.addEventListener("dragover", (e) => e.preventDefault());
window.addEventListener("drop", (e) => e.preventDefault());
$("export-button").addEventListener("click", () => {
  if (!latestResult) return;
  const { annotated_image, ...report } = latestResult;
  const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }));
  const anchor = document.createElement("a");
  anchor.href = url; anchor.download = `inspection-${report.inspection_id}.json`;
  document.body.appendChild(anchor); anchor.click(); anchor.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
$("help-button").addEventListener("click", () => $("help-dialog").showModal());
$("close-help").addEventListener("click", () => $("help-dialog").close());
window.addEventListener("pagehide", () => { if (previewURL) URL.revokeObjectURL(previewURL); });
refreshHealth();
setInterval(refreshHealth, 15000);
