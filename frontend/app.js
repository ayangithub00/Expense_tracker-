const API_BASE = window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

const state = {
  categories: [],
  expenses: [],
  page: 1,
  pageSize: 10,
  editingId: null,
};

const els = {
  statusPill: document.getElementById("status-pill"),
  alertBox: document.getElementById("alert-box"),
  summaryMonth: document.getElementById("summary-month"),
  monthlyTotal: document.getElementById("monthly-total"),
  monthlyLabel: document.getElementById("monthly-label"),
  categorySummaryList: document.getElementById("category-summary-list"),
  categorySummaryScope: document.getElementById("category-summary-scope"),
  formHeading: document.getElementById("form-heading"),
  expenseForm: document.getElementById("expense-form"),
  expenseId: document.getElementById("expense-id"),
  title: document.getElementById("title"),
  amount: document.getElementById("amount"),
  expenseDate: document.getElementById("expense-date"),
  categoryId: document.getElementById("category-id"),
  note: document.getElementById("note"),
  submitBtn: document.getElementById("submit-btn"),
  cancelEditBtn: document.getElementById("cancel-edit-btn"),
  categoryForm: document.getElementById("category-form"),
  newCategoryName: document.getElementById("new-category-name"),
  categoryList: document.getElementById("category-list"),
  filterForm: document.getElementById("filter-form"),
  filterStart: document.getElementById("filter-start"),
  filterEnd: document.getElementById("filter-end"),
  filterCategory: document.getElementById("filter-category"),
  clearFiltersBtn: document.getElementById("clear-filters-btn"),
  pageSize: document.getElementById("page-size"),
  expensesTbody: document.getElementById("expenses-tbody"),
  prevPageBtn: document.getElementById("prev-page-btn"),
  nextPageBtn: document.getElementById("next-page-btn"),
  pageInfo: document.getElementById("page-info"),
};

let alertTimer = null;

// Return today's local date in YYYY-MM-DD format.
function todayISO() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

// Return the current local month in YYYY-MM format.
function currentMonthISO() {
  return todayISO().slice(0, 7);
}

// Format a numeric amount to two decimal places for display.
function formatMoney(value) {
  const num = Number(value);
  if (Number.isNaN(num)) return "0.00";
  return num.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

// Escape HTML special characters in user text to prevent XSS.
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// Show an error or success banner at the top of the page.
function showAlert(message, type = "error") {
  clearTimeout(alertTimer);
  els.alertBox.textContent = message;
  els.alertBox.className = `alert ${type}`;
  if (type === "success") {
    alertTimer = setTimeout(() => {
      els.alertBox.className = "alert hidden";
    }, 3000);
  }
}

// Hide the alert banner and clear any pending auto-hide timer.
function clearAlert() {
  clearTimeout(alertTimer);
  els.alertBox.className = "alert hidden";
}

// Update the connection status badge in the header.
function setStatus(online) {
  els.statusPill.textContent = online ? "Connected" : "Backend offline";
  els.statusPill.className = `status-pill ${online ? "online" : "offline"}`;
}

// Send a JSON request to the FastAPI backend and format any API errors.
async function apiRequest(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {}),
      },
      ...options,
    });
  } catch {
    setStatus(false);
    throw new Error("Could not reach the backend server. Is uvicorn running?");
  }

  setStatus(true);

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    let msg = `Request failed (${response.status})`;
    if (data && data.detail) {
      if (typeof data.detail === "string") {
        msg = data.detail;
      } else if (Array.isArray(data.detail)) {
        msg = data.detail
          .map((err) => {
            const loc = Array.isArray(err.loc) ? err.loc[err.loc.length - 1] : "";
            return loc ? `${loc}: ${err.msg}` : err.msg;
          })
          .join("; ");
      }
    }
    throw new Error(msg);
  }

  return data;
}

// Look up a category name by its numeric ID.
function categoryNameById(id) {
  const match = state.categories.find((c) => c.id === id);
  return match ? match.name : `Category #${id}`;
}

// Populate category dropdowns and the category chips list.
function renderCategories() {
  const prevFormVal = els.categoryId.value;
  const prevFilterVal = els.filterCategory.value;

  if (state.categories.length === 0) {
    els.categoryId.innerHTML = '<option value="">Add a category below first</option>';
  } else {
    els.categoryId.innerHTML =
      '<option value="">Select a category</option>' +
      state.categories
        .map((c) => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
        .join("");
  }

  els.filterCategory.innerHTML =
    '<option value="">All categories</option>' +
    state.categories
      .map((c) => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
      .join("");

  if (prevFormVal && state.categories.some((c) => String(c.id) === prevFormVal)) {
    els.categoryId.value = prevFormVal;
  }
  if (prevFilterVal && state.categories.some((c) => String(c.id) === prevFilterVal)) {
    els.filterCategory.value = prevFilterVal;
  }

  if (state.categories.length === 0) {
    els.categoryList.innerHTML = '<li class="muted small">No categories yet.</li>';
    return;
  }

  els.categoryList.innerHTML = state.categories
    .map(
      (c) => `
      <li class="category-chip">
        <span>${escapeHtml(c.name)}</span>
        <button
          type="button"
          class="chip-delete"
          data-delete-cat="${c.id}"
          data-cat-name="${escapeHtml(c.name)}"
          title="Delete category"
          aria-label="Delete ${escapeHtml(c.name)}"
        >&times;</button>
      </li>
    `
    )
    .join("");
}

// Render the expenses table rows and update pagination button states.
function renderExpenses() {
  if (state.expenses.length === 0) {
    els.expensesTbody.innerHTML =
      '<tr><td colspan="5" class="empty-cell">No expenses found for the current view.</td></tr>';
  } else {
    els.expensesTbody.innerHTML = state.expenses
      .map((exp) => {
        const noteHtml = exp.note
          ? `<div class="note-text">${escapeHtml(exp.note)}</div>`
          : "";
        return `
          <tr>
            <td>${escapeHtml(exp.expense_date)}</td>
            <td>
              <div>${escapeHtml(exp.title)}</div>
              ${noteHtml}
            </td>
            <td><span class="badge">${escapeHtml(categoryNameById(exp.category_id))}</span></td>
            <td class="right amount-cell">${formatMoney(exp.amount)}</td>
            <td class="right actions-cell">
              <button type="button" class="btn btn-ghost btn-sm" data-edit-exp="${exp.id}">Edit</button>
              <button type="button" class="btn btn-ghost btn-sm btn-danger-text" data-delete-exp="${exp.id}">Delete</button>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  els.pageInfo.textContent = `Page ${state.page}`;
  els.prevPageBtn.disabled = state.page <= 1;
  els.nextPageBtn.disabled = state.expenses.length < state.pageSize;
}

// Render the spending-by-category horizontal bar breakdown.
function renderCategorySummary(rows) {
  if (!rows || rows.length === 0) {
    els.categorySummaryList.innerHTML = '<p class="muted small">No expenses in this range.</p>';
    return;
  }

  const maxTotal = Math.max(...rows.map((r) => Number(r.total) || 0), 1);
  const sorted = [...rows].sort((a, b) => Number(b.total) - Number(a.total));

  els.categorySummaryList.innerHTML = sorted
    .map((row) => {
      const val = Number(row.total) || 0;
      const pct = Math.max(4, Math.round((val / maxTotal) * 100));
      return `
        <div class="cat-bar-row">
          <span class="cat-bar-name" title="${escapeHtml(row.category)}">${escapeHtml(row.category)}</span>
          <div class="cat-bar-track">
            <div class="cat-bar-fill" style="width: ${pct}%"></div>
          </div>
          <span class="cat-bar-amount">${formatMoney(val)}</span>
        </div>
      `;
    })
    .join("");
}

// Fetch all categories from the backend and re-render category UI.
async function loadCategories() {
  state.categories = await apiRequest("/categories");
  renderCategories();
}

// Fetch filtered and paginated expenses from the backend.
async function loadExpenses() {
  const params = new URLSearchParams({
    page: String(state.page),
    page_size: String(state.pageSize),
  });
  if (els.filterStart.value) params.set("start_date", els.filterStart.value);
  if (els.filterEnd.value) params.set("end_date", els.filterEnd.value);
  if (els.filterCategory.value) params.set("category_id", els.filterCategory.value);

  const rows = await apiRequest(`/expenses?${params.toString()}`);
  if (rows.length === 0 && state.page > 1) {
    state.page -= 1;
    return loadExpenses();
  }
  state.expenses = rows;
  renderExpenses();
}

// Fetch monthly total and category totals from the summary endpoints.
async function loadSummary() {
  const month = els.summaryMonth.value || currentMonthISO();
  const monthlyPromise = apiRequest(`/summary/monthly?month=${encodeURIComponent(month)}`);

  const catParams = new URLSearchParams();
  if (els.filterStart.value) catParams.set("start_date", els.filterStart.value);
  if (els.filterEnd.value) catParams.set("end_date", els.filterEnd.value);
  const catQuery = catParams.toString() ? `?${catParams.toString()}` : "";
  const categoryPromise = apiRequest(`/summary/by-category${catQuery}`);

  const [monthly, byCategory] = await Promise.all([monthlyPromise, categoryPromise]);

  els.monthlyTotal.textContent = formatMoney(monthly.total);
  els.monthlyLabel.textContent = `Total for ${monthly.month}`;

  if (els.filterStart.value || els.filterEnd.value) {
    const start = els.filterStart.value || "...";
    const end = els.filterEnd.value || "...";
    els.categorySummaryScope.textContent = `${start} to ${end}`;
  } else {
    els.categorySummaryScope.textContent = "All time";
  }

  renderCategorySummary(byCategory);
}

// Reload categories, expenses, and summary panels together.
async function refreshAll() {
  await loadCategories();
  await Promise.all([loadExpenses(), loadSummary()]);
}

// Fill the form with an existing expense to switch into edit mode.
function enterEditMode(expense) {
  state.editingId = expense.id;
  els.formHeading.textContent = "Edit Expense";
  els.submitBtn.textContent = "Save Changes";
  els.cancelEditBtn.classList.remove("hidden");

  els.title.value = expense.title;
  els.amount.value = Number(expense.amount).toFixed(2);
  els.expenseDate.value = expense.expense_date;
  els.categoryId.value = String(expense.category_id);
  els.note.value = expense.note || "";
  els.title.focus();
}

// Reset the form back to Add Expense mode.
function exitEditMode() {
  state.editingId = null;
  els.formHeading.textContent = "Add Expense";
  els.submitBtn.textContent = "Add Expense";
  els.cancelEditBtn.classList.add("hidden");
  els.expenseForm.reset();
  els.expenseDate.value = todayISO();
}

els.expenseForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();

  if (!els.categoryId.value) {
    showAlert("Please create and select a category first.");
    return;
  }

  const payload = {
    title: els.title.value.trim(),
    amount: Number(els.amount.value),
    expense_date: els.expenseDate.value,
    category_id: Number(els.categoryId.value),
    note: els.note.value.trim() || null,
  };

  try {
    if (state.editingId !== null) {
      await apiRequest(`/expenses/${state.editingId}`, {
        method: "PATCH",
        body: JSON.stringify(payload),
      });
      exitEditMode();
      showAlert("Expense updated.", "success");
    } else {
      await apiRequest("/expenses", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      els.expenseForm.reset();
      els.expenseDate.value = todayISO();
      state.page = 1;
      showAlert("Expense added.", "success");
    }
    await Promise.all([loadExpenses(), loadSummary()]);
  } catch (err) {
    showAlert(err.message);
  }
});

els.cancelEditBtn.addEventListener("click", () => {
  clearAlert();
  exitEditMode();
});

els.categoryForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();
  const name = els.newCategoryName.value.trim();
  if (!name) return;

  try {
    const created = await apiRequest("/categories", {
      method: "POST",
      body: JSON.stringify({ name }),
    });
    els.newCategoryName.value = "";
    await loadCategories();
    els.categoryId.value = String(created.id);
    showAlert(`Category "${created.name}" added.`, "success");
  } catch (err) {
    showAlert(err.message);
  }
});

els.categoryList.addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-delete-cat]");
  if (!btn) return;
  clearAlert();

  const id = Number(btn.dataset.deleteCat);
  const name = btn.dataset.catName;
  if (!confirm(`Delete category "${name}"?`)) return;

  try {
    await apiRequest(`/categories/${id}`, { method: "DELETE" });
    await Promise.all([loadCategories(), loadSummary()]);
    showAlert(`Category "${name}" deleted.`, "success");
  } catch (err) {
    showAlert(err.message);
  }
});

els.expensesTbody.addEventListener("click", async (e) => {
  const editBtn = e.target.closest("[data-edit-exp]");
  if (editBtn) {
    clearAlert();
    const id = Number(editBtn.dataset.editExp);
    const exp = state.expenses.find((item) => item.id === id);
    if (exp) enterEditMode(exp);
    return;
  }

  const delBtn = e.target.closest("[data-delete-exp]");
  if (delBtn) {
    clearAlert();
    const id = Number(delBtn.dataset.deleteExp);
    const exp = state.expenses.find((item) => item.id === id);
    const label = exp ? exp.title : `#${id}`;
    if (!confirm(`Delete expense "${label}"?`)) return;

    try {
      await apiRequest(`/expenses/${id}`, { method: "DELETE" });
      if (state.editingId === id) exitEditMode();
      await Promise.all([loadExpenses(), loadSummary()]);
      showAlert("Expense deleted.", "success");
    } catch (err) {
      showAlert(err.message);
    }
  }
});

els.filterForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAlert();
  state.page = 1;
  try {
    await Promise.all([loadExpenses(), loadSummary()]);
  } catch (err) {
    showAlert(err.message);
  }
});

els.clearFiltersBtn.addEventListener("click", async () => {
  clearAlert();
  els.filterStart.value = "";
  els.filterEnd.value = "";
  els.filterCategory.value = "";
  state.page = 1;
  try {
    await Promise.all([loadExpenses(), loadSummary()]);
  } catch (err) {
    showAlert(err.message);
  }
});

els.pageSize.addEventListener("change", async () => {
  state.pageSize = Number(els.pageSize.value);
  state.page = 1;
  try {
    await loadExpenses();
  } catch (err) {
    showAlert(err.message);
  }
});

els.prevPageBtn.addEventListener("click", async () => {
  if (state.page <= 1) return;
  state.page -= 1;
  try {
    await loadExpenses();
  } catch (err) {
    showAlert(err.message);
  }
});

els.nextPageBtn.addEventListener("click", async () => {
  state.page += 1;
  try {
    await loadExpenses();
  } catch (err) {
    showAlert(err.message);
  }
});

els.summaryMonth.addEventListener("change", async () => {
  clearAlert();
  try {
    await loadSummary();
  } catch (err) {
    showAlert(err.message);
  }
});

// Set default dates and load initial data when the page opens.
async function init() {
  els.expenseDate.value = todayISO();
  els.summaryMonth.value = currentMonthISO();

  try {
    await refreshAll();
  } catch (err) {
    showAlert(err.message);
    els.expensesTbody.innerHTML =
      '<tr><td colspan="5" class="empty-cell">Unable to load expenses.</td></tr>';
  }
}

init();
