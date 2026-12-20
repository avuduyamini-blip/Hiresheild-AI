
const $ = id => document.getElementById(id);

const fileInput = $("imageFile");

// File selection
fileInput.addEventListener("change", () => {
  $("fileName").textContent = fileInput.files[0]?.name || "";
});

// Translate risk verdicts
function translateVerdict(verdict) {
  const value = String(verdict || "").toUpperCase();

  const verdictKeys = {
    "LOW RISK": "riskLow",
    "MEDIUM RISK": "riskMedium",
    "HIGH RISK": "riskHigh",
    "VERY HIGH RISK": "riskVeryHigh"
  };

  return verdictKeys[value]
    ? translate(verdictKeys[value])
    : verdict;
}

// Analysis button
$("checkBtn").addEventListener("click", async () => {
  const file = fileInput.files[0];
  const text = $("offerText").value.trim();

  if (!file && !text) {
    alert(translate("errorEmpty"));
    return;
  }

  const btn = $("checkBtn");
  const btnText = btn.querySelector('[data-i18n="analyse"]');

  btn.disabled = true;

  if (btnText) {
    btnText.textContent = translate("analysing");
  }

  try {
    let response;

    if (file) {
      const form = new FormData();
      form.append("file", file);

      response = await fetch("/api/upload", {
        method: "POST",
        body: form
      });

    } else {
      response = await fetch("/api/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ text })
      });
    }

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || translate("analysisFailed"));
    }

    showResult(data);

  } catch (e) {
    alert(e.message);

  } finally {
    btn.disabled = false;

    if (btnText) {
      btnText.textContent = translate("analyse");
    }
  }
});

// Display analysis result
function showResult(d) {
  $("emptyState").hidden = true;
  $("result").hidden = false;

  $("score").textContent = d.risk_score;

  $("verdict").textContent = translateVerdict(d.verdict);
  $("verdict").className = "verdict " + d.verdict;

  $("meterFill").style.width = d.risk_score + "%";

  $("meterFill").className =
    d.risk_score >= 60 ? "high" :
    d.risk_score >= 25 ? "mid" : "";

  $("advice").textContent = d.advice;

  $("flagCount").textContent =
    d.red_flags.length + " " + translate("found");

  $("flags").innerHTML = d.red_flags.length
    ? d.red_flags.map(f =>
        `<div class="flag">
          <b>${escapeHtml(f.type.replaceAll("_", " ").toUpperCase())} · “${escapeHtml(f.matched_text)}”</b>
          <p>${escapeHtml(f.explanation)}</p>
        </div>`
      ).join("")
    : `<div class="no-flags">${escapeHtml(translate("noFlags"))}</div>`;

  $("modelPrediction").textContent =
    d.model.prediction === "Not trained"
      ? translate("notTrained")
      : d.model.prediction;

  $("modelConfidence").textContent =
    d.model.confidence == null
      ? translate("trainModel")
      : Math.round(d.model.confidence * 100) + "%";

  $("features").innerHTML = (d.model.top_features || []).length
    ? d.model.top_features.map(w =>
        `<span>${escapeHtml(w)}</span>`
      ).join("")
    : `<span>${escapeHtml(translate("noFeatures"))}</span>`;

  const second = $("secondOpinion");

  if (d.second_opinion) {
    second.hidden = false;
    second.textContent =
      translate("secondOpinion") + " · " + d.second_opinion.message;
  } else {
    second.hidden = true;
  }

  $("timing").textContent =
    translate("analysisTime") + ": " + d.processing_ms + " ms";

  $("disclaimer").textContent = d.note;
}

// Protect displayed text
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  }[c]));
}

// MULTILINGUAL SUPPORT
document.addEventListener("DOMContentLoaded", function () {

  const languageSelect = $("languageSelect");

  if (languageSelect) {
    languageSelect.addEventListener("change", function () {
      changeLanguage(this.value);

      // Update analysis button if it is not processing
      const btn = $("checkBtn");

      if (btn && !btn.disabled) {
        const btnText = btn.querySelector('[data-i18n="analyse"]');

        if (btnText) {
          btnText.textContent = translate("analyse");
        }
      }
    });
  }

  updateLanguage();
});
