/**
 * app.js - Client-side logic untuk TodoList + MLOps live preview & retrain
 */

document.addEventListener("DOMContentLoaded", () => {
  // --- Filter Tabs ---
  const tabs = document.querySelectorAll(".tab-btn");
  const todoItems = document.querySelectorAll(".todo-item");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => {
        t.classList.remove("active");
        t.setAttribute("aria-selected", "false");
      });
      tab.classList.add("active");
      tab.setAttribute("aria-selected", "true");

      const filter = tab.dataset.filter;
      todoItems.forEach((item) => {
        const isDone = item.dataset.done === "true";
        let show = false;
        if (filter === "all") show = true;
        else if (filter === "active") show = !isDone;
        else if (filter === "done") show = isDone;
        item.style.display = show ? "flex" : "none";
      });

      const emptyState = document.getElementById("empty-state");
      const listContainer = document.getElementById("todo-list");
      const visibleItems = [...todoItems].filter((i) => i.style.display !== "none");

      if (emptyState) {
        emptyState.style.display = visibleItems.length === 0 ? "flex" : "none";
      } else if (visibleItems.length === 0 && listContainer) {
        if (!document.getElementById("dynamic-empty")) {
          const placeholder = document.createElement("div");
          placeholder.className = "empty-state";
          placeholder.id = "dynamic-empty";
          placeholder.innerHTML = `
            <div class="empty-icon">🔍</div>
            <p class="empty-title">Tidak ada tugas di kategori ini</p>
          `;
          listContainer.appendChild(placeholder);
        }
      }

      const dynamicEmpty = document.getElementById("dynamic-empty");
      if (dynamicEmpty && visibleItems.length > 0) {
        dynamicEmpty.remove();
      }
    });
  });

  // --- Input autofocus & Escape clear ---
  const input = document.getElementById("todo-input");
  const mlPreview = document.getElementById("ml-preview");
  let previewTimer = null;

  if (input) {
    input.focus();
    input.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        input.value = "";
        input.blur();
      }
    });

    // Live ML prediction preview saat mengetik
    input.addEventListener("input", () => {
      clearTimeout(previewTimer);
      const title = input.value.trim();
      if (title.length < 3 || !mlPreview) {
        if (mlPreview) mlPreview.innerHTML = `<span class="ml-preview-label">🤖 Prediksi ML: —</span>`;
        return;
      }
      previewTimer = setTimeout(async () => {
        try {
          const resp = await fetch("/api/ml/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title }),
          });
          if (!resp.ok) return;
          const data = await resp.json();
          const confPct = Math.round((data.confidence || 0) * 100);
          mlPreview.innerHTML = `<span class="ml-preview-label">🤖 ${data.category} • ${data.priority} (${confPct}%)</span>`;
        } catch (_err) {
          // Abaikan jika offline
        }
      }, 250);
    });
  }

  // --- Form submit: disable button sementara ---
  const addForm = document.getElementById("add-form");
  const addBtn = document.getElementById("add-btn");
  if (addForm && addBtn) {
    addForm.addEventListener("submit", () => {
      addBtn.disabled = true;
      addBtn.innerHTML = `<span class="btn-icon">⏳</span><span>Menambahkan...</span>`;
    });
  }

  // --- Tombol Retrain MLOps ---
  const retrainBtn = document.getElementById("retrain-btn");
  if (retrainBtn) {
    retrainBtn.addEventListener("click", async () => {
      retrainBtn.disabled = true;
      retrainBtn.textContent = "⏳ Training...";
      try {
        const resp = await fetch("/api/ml/retrain", { method: "POST" });
        if (resp.ok) {
          const data = await resp.json();
          const m = data.metrics || {};
          const verEl = document.getElementById("ml-version");
          const catEl = document.getElementById("ml-cat-acc");
          const priEl = document.getElementById("ml-pri-acc");
          if (verEl && m.version) verEl.textContent = m.version;
          if (catEl && m.category_accuracy != null) {
            catEl.textContent = `${(m.category_accuracy * 100).toFixed(1)}%`;
          }
          if (priEl && m.priority_accuracy != null) {
            priEl.textContent = `${(m.priority_accuracy * 100).toFixed(1)}%`;
          }
        }
      } finally {
        retrainBtn.disabled = false;
        retrainBtn.textContent = "↻ Retrain Model";
      }
    });
  }
});
