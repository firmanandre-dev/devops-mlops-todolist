/**
 * app.js - Client-side logic untuk TodoList
 * Fitur: filter tab (tanpa reload), animasi, UX enhancements
 */

document.addEventListener("DOMContentLoaded", () => {
  // --- Filter Tabs ---
  const tabs = document.querySelectorAll(".tab-btn");
  const todoItems = document.querySelectorAll(".todo-item");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      // Update active tab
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

      // Show empty state jika tidak ada item yang terlihat
      const emptyState = document.getElementById("empty-state");
      const listContainer = document.getElementById("todo-list");
      const visibleItems = [...todoItems].filter((i) => i.style.display !== "none");

      if (emptyState) {
        emptyState.style.display = visibleItems.length === 0 ? "flex" : "none";
      } else if (visibleItems.length === 0 && listContainer) {
        const placeholder = document.createElement("div");
        placeholder.className = "empty-state";
        placeholder.id = "dynamic-empty";
        placeholder.innerHTML = `
          <div class="empty-icon">🔍</div>
          <p class="empty-title">Tidak ada tugas di kategori ini</p>
        `;
        listContainer.appendChild(placeholder);
      }

      // Hapus dynamic empty state jika sudah ada item
      const dynamicEmpty = document.getElementById("dynamic-empty");
      if (dynamicEmpty && visibleItems.length > 0) {
        dynamicEmpty.remove();
      }
    });
  });

  // --- Input autofocus ---
  const input = document.getElementById("todo-input");
  if (input) input.focus();

  // --- Form submit: disable button sementara untuk mencegah double submit ---
  const addForm = document.getElementById("add-form");
  const addBtn = document.getElementById("add-btn");

  if (addForm && addBtn) {
    addForm.addEventListener("submit", () => {
      addBtn.disabled = true;
      addBtn.innerHTML = `<span class="btn-icon">⏳</span><span>Menambahkan...</span>`;
    });
  }

  // --- Keyboard shortcut: Enter submit, Escape clear --- 
  if (input) {
    input.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        input.value = "";
        input.blur();
      }
    });
  }
});
