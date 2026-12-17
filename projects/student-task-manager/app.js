/**
 * Interactive Student Task Management Application
 * Pure client-side implementation using safe DOM APIs and localStorage persistence.
 */

(function () {
  "use strict";

  const STORAGE_KEY = "cs_portfolio_student_tasks_v1";
  const THEME_KEY = "portfolio-theme";
  const PRIORITY_WEIGHT = { high: 3, medium: 2, low: 1 };

  const state = {
    tasks: [],
    filter: "all",
    search: "",
    sortBy: "deadline-asc",
    pendingConfirmAction: null
  };

  // DOM References
  const elements = {
    themeToggle: document.getElementById("theme-toggle"),
    themeLabel: document.getElementById("theme-label"),
    loadDemoBtn: document.getElementById("load-demo-btn"),
    statusBanner: document.getElementById("status-banner"),
    statTotal: document.getElementById("stat-total"),
    statPending: document.getElementById("stat-pending"),
    statCompleted: document.getElementById("stat-completed"),
    statOverdue: document.getElementById("stat-overdue"),
    completionPercent: document.getElementById("completion-percent"),
    progressBarContainer: document.getElementById("progress-bar-container"),
    progressFill: document.getElementById("progress-fill"),
    formHeading: document.getElementById("form-heading"),
    taskForm: document.getElementById("task-form"),
    editingTaskId: document.getElementById("editing-task-id"),
    titleInput: document.getElementById("task-title"),
    moduleInput: document.getElementById("task-module"),
    prioritySelect: document.getElementById("task-priority"),
    deadlineInput: document.getElementById("task-deadline"),
    notesInput: document.getElementById("task-notes"),
    titleError: document.getElementById("title-error"),
    deadlineError: document.getElementById("deadline-error"),
    submitBtn: document.getElementById("submit-btn"),
    cancelEditBtn: document.getElementById("cancel-edit-btn"),
    clearCompletedBtn: document.getElementById("clear-completed-btn"),
    searchInput: document.getElementById("search-input"),
    filterButtons: document.querySelectorAll(".filter-chip"),
    sortSelect: document.getElementById("sort-select"),
    taskList: document.getElementById("task-list"),
    emptyState: document.getElementById("empty-state"),
    emptyTitle: document.getElementById("empty-title"),
    emptySubtitle: document.getElementById("empty-subtitle"),
    confirmDialog: document.getElementById("confirm-dialog"),
    confirmTitle: document.getElementById("confirm-title"),
    confirmMessage: document.getElementById("confirm-message"),
    confirmCancelBtn: document.getElementById("confirm-cancel-btn"),
    confirmProceedBtn: document.getElementById("confirm-proceed-btn")
  };

  function getTodayIsoDate() {
    const now = new Date();
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
  }

  function offsetDateIso(daysOffset) {
    const date = new Date();
    date.setDate(date.getDate() + daysOffset);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
  }

  function isValidIsoDate(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
      return false;
    }
    const [y, m, d] = value.split("-").map(Number);
    const parsed = new Date(Date.UTC(y, m - 1, d));
    return (
      parsed.getUTCFullYear() === y &&
      parsed.getUTCMonth() === m - 1 &&
      parsed.getUTCDate() === d
    );
  }

  function isOverdue(task) {
    return !task.completed && task.deadline < getTodayIsoDate();
  }

  function announce(message, isError) {
    elements.statusBanner.textContent = message;
    elements.statusBanner.classList.add("is-visible");
    elements.statusBanner.classList.toggle("is-error", Boolean(isError));
  }

  function applyTheme(theme) {
    const resolved = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", resolved);
    elements.themeToggle.setAttribute("aria-pressed", String(resolved === "dark"));
    elements.themeLabel.textContent = resolved === "dark" ? "Light Mode" : "Dark Mode";
    try {
      localStorage.setItem(THEME_KEY, resolved);
    } catch (_err) {
      // Ignore storage quota errors in restricted browsing modes.
    }
  }

  function initTheme() {
    let saved = "light";
    try {
      const stored = localStorage.getItem(THEME_KEY);
      if (stored === "dark" || stored === "light") {
        saved = stored;
      } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
        saved = "dark";
      }
    } catch (_err) {
      saved = "light";
    }
    applyTheme(saved);
  }

  function loadTasksFromStorage() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) {
        return [];
      }
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) {
        return [];
      }
      return parsed.filter(
        (item) =>
          item &&
          typeof item.id === "string" &&
          typeof item.title === "string" &&
          typeof item.deadline === "string" &&
          typeof item.priority === "string"
      );
    } catch (_err) {
      announce("Stored task data could not be read; starting with an empty list.", true);
      return [];
    }
  }

  function saveTasksToStorage() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.tasks));
    } catch (_err) {
      announce("Unable to persist tasks to browser localStorage.", true);
    }
  }

  function generateTaskId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
      return window.crypto.randomUUID();
    }
    return `task-${Date.now()}-${Math.floor(Math.random() * 10000)}`;
  }

  function clearValidationErrors() {
    elements.titleError.hidden = true;
    elements.titleError.textContent = "";
    elements.deadlineError.hidden = true;
    elements.deadlineError.textContent = "";
  }

  function validateFormInput() {
    clearValidationErrors();
    let valid = true;

    const title = elements.titleInput.value.trim();
    const deadline = elements.deadlineInput.value.trim();

    if (!title) {
      elements.titleError.textContent = "Please enter a task title.";
      elements.titleError.hidden = false;
      valid = false;
    } else if (title.length < 2) {
      elements.titleError.textContent = "Task title must be at least 2 characters.";
      elements.titleError.hidden = false;
      valid = false;
    }

    if (!deadline || !isValidIsoDate(deadline)) {
      elements.deadlineError.textContent = "Please select a valid deadline date.";
      elements.deadlineError.hidden = false;
      valid = false;
    }

    return valid;
  }

  function resetFormToCreateMode() {
    elements.taskForm.reset();
    elements.editingTaskId.value = "";
    elements.prioritySelect.value = "medium";
    elements.deadlineInput.value = offsetDateIso(3);
    elements.formHeading.textContent = "Create New Task";
    elements.submitBtn.textContent = "Add Task";
    elements.cancelEditBtn.hidden = true;
    clearValidationErrors();
  }

  function startEditingTask(taskId) {
    const task = state.tasks.find((item) => item.id === taskId);
    if (!task) {
      return;
    }
    elements.editingTaskId.value = task.id;
    elements.titleInput.value = task.title;
    elements.moduleInput.value = task.module || "";
    elements.prioritySelect.value = task.priority;
    elements.deadlineInput.value = task.deadline;
    elements.notesInput.value = task.notes || "";
    elements.formHeading.textContent = "Edit Task";
    elements.submitBtn.textContent = "Save Changes";
    elements.cancelEditBtn.hidden = false;
    clearValidationErrors();
    elements.titleInput.focus();
  }

  function openConfirmDialog(title, message, proceedLabel, onConfirm) {
    elements.confirmTitle.textContent = title;
    elements.confirmMessage.textContent = message;
    elements.confirmProceedBtn.textContent = proceedLabel;
    state.pendingConfirmAction = onConfirm;

    if (typeof elements.confirmDialog.showModal === "function") {
      elements.confirmDialog.showModal();
    } else {
      onConfirm();
    }
  }

  function closeConfirmDialog() {
    state.pendingConfirmAction = null;
    if (elements.confirmDialog.open) {
      elements.confirmDialog.close();
    }
  }

  function updateStatistics() {
    const total = state.tasks.length;
    const completed = state.tasks.filter((t) => t.completed).length;
    const pending = total - completed;
    const overdue = state.tasks.filter((t) => isOverdue(t)).length;
    const percentage = total === 0 ? 0 : Math.round((completed / total) * 100);

    elements.statTotal.textContent = String(total);
    elements.statPending.textContent = String(pending);
    elements.statCompleted.textContent = String(completed);
    elements.statOverdue.textContent = String(overdue);

    elements.completionPercent.textContent = `${percentage}%`;
    elements.progressFill.style.width = `${percentage}%`;
    elements.progressBarContainer.setAttribute("aria-valuenow", String(percentage));

    elements.clearCompletedBtn.hidden = completed === 0;
  }

  function getVisibleTasks() {
    const query = state.search.trim().toLowerCase();

    const filtered = state.tasks.filter((task) => {
      if (state.filter === "pending" && task.completed) {
        return false;
      }
      if (state.filter === "completed" && !task.completed) {
        return false;
      }
      if (state.filter === "overdue" && !isOverdue(task)) {
        return false;
      }
      if (query) {
        const haystack = `${task.title} ${task.module || ""} ${task.notes || ""}`.toLowerCase();
        if (!haystack.includes(query)) {
          return false;
        }
      }
      return true;
    });

    const sorted = filtered.slice();
    sorted.sort((a, b) => {
      if (state.sortBy === "deadline-asc") {
        return a.deadline.localeCompare(b.deadline) || PRIORITY_WEIGHT[b.priority] - PRIORITY_WEIGHT[a.priority];
      }
      if (state.sortBy === "deadline-desc") {
        return b.deadline.localeCompare(a.deadline);
      }
      if (state.sortBy === "priority-desc") {
        return PRIORITY_WEIGHT[b.priority] - PRIORITY_WEIGHT[a.priority] || a.deadline.localeCompare(b.deadline);
      }
      if (state.sortBy === "priority-asc") {
        return PRIORITY_WEIGHT[a.priority] - PRIORITY_WEIGHT[b.priority] || a.deadline.localeCompare(b.deadline);
      }
      return (b.createdAt || "").localeCompare(a.createdAt || "");
    });

    return sorted;
  }

  function buildTaskCardElement(task) {
    const overdue = isOverdue(task);
    const card = document.createElement("article");
    card.className = "task-card";
    if (task.completed) {
      card.classList.add("is-completed");
    } else if (overdue) {
      card.classList.add("is-overdue");
    }
    card.dataset.taskId = task.id;

    // Top row: checkbox + title + badges
    const topRow = document.createElement("div");
    topRow.className = "task-top";

    const titleWrap = document.createElement("div");
    titleWrap.className = "task-title-wrap";

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.className = "task-checkbox";
    checkbox.checked = Boolean(task.completed);
    checkbox.setAttribute("aria-label", `Mark "${task.title}" as completed`);
    checkbox.addEventListener("change", () => toggleTaskCompletion(task.id));

    const textBlock = document.createElement("div");
    const titleEl = document.createElement("h3");
    titleEl.className = "task-title";
    titleEl.textContent = task.title;
    textBlock.appendChild(titleEl);

    if (task.module) {
      const moduleEl = document.createElement("span");
      moduleEl.className = "task-module";
      moduleEl.textContent = task.module;
      textBlock.appendChild(moduleEl);
    }

    titleWrap.appendChild(checkbox);
    titleWrap.appendChild(textBlock);

    const badges = document.createElement("div");
    badges.className = "task-badges";

    const priorityBadge = document.createElement("span");
    priorityBadge.className = `badge badge-${task.priority}`;
    priorityBadge.textContent = `${task.priority.charAt(0).toUpperCase()}${task.priority.slice(1)} Priority`;
    badges.appendChild(priorityBadge);

    if (task.completed) {
      const doneBadge = document.createElement("span");
      doneBadge.className = "badge badge-done";
      doneBadge.textContent = "Completed";
      badges.appendChild(doneBadge);
    } else if (overdue) {
      const overdueBadge = document.createElement("span");
      overdueBadge.className = "badge badge-overdue";
      overdueBadge.textContent = "Overdue";
      badges.appendChild(overdueBadge);
    }

    topRow.appendChild(titleWrap);
    topRow.appendChild(badges);
    card.appendChild(topRow);

    if (task.notes) {
      const notesEl = document.createElement("p");
      notesEl.className = "task-notes";
      notesEl.textContent = task.notes;
      card.appendChild(notesEl);
    }

    // Footer: deadline + Edit/Delete actions
    const footer = document.createElement("div");
    footer.className = "task-footer";

    const deadlineSpan = document.createElement("span");
    deadlineSpan.textContent = `Deadline: ${task.deadline}`;

    const actions = document.createElement("div");
    actions.className = "task-actions";

    const editBtn = document.createElement("button");
    editBtn.type = "button";
    editBtn.className = "btn btn-secondary btn-sm";
    editBtn.textContent = "Edit";
    editBtn.setAttribute("aria-label", `Edit task "${task.title}"`);
    editBtn.addEventListener("click", () => startEditingTask(task.id));

    const deleteBtn = document.createElement("button");
    deleteBtn.type = "button";
    deleteBtn.className = "btn btn-ghost btn-sm";
    deleteBtn.textContent = "Delete";
    deleteBtn.setAttribute("aria-label", `Delete task "${task.title}"`);
    deleteBtn.addEventListener("click", () => {
      openConfirmDialog(
        "Delete Task",
        `Delete "${task.title}"? This action cannot be undone.`,
        "Delete Task",
        () => deleteTask(task.id)
      );
    });

    actions.appendChild(editBtn);
    actions.appendChild(deleteBtn);
    footer.appendChild(deadlineSpan);
    footer.appendChild(actions);
    card.appendChild(footer);

    return card;
  }

  function render() {
    updateStatistics();
    const visible = getVisibleTasks();

    // Clear existing cards safely
    while (elements.taskList.firstChild) {
      elements.taskList.removeChild(elements.taskList.firstChild);
    }

    if (visible.length === 0) {
      elements.emptyState.hidden = false;
      if (state.tasks.length === 0) {
        elements.emptyTitle.textContent = "No tasks stored yet";
        elements.emptySubtitle.textContent =
          "Add a task on the left, or click 'Load Sample Tasks' to inspect synthetic demonstration items.";
      } else {
        elements.emptyTitle.textContent = "No matching tasks";
        elements.emptySubtitle.textContent =
          "Try clearing your search term or switching the active status filter.";
      }
      return;
    }

    elements.emptyState.hidden = true;
    const fragment = document.createDocumentFragment();
    visible.forEach((task) => {
      fragment.appendChild(buildTaskCardElement(task));
    });
    elements.taskList.appendChild(fragment);
  }

  function toggleTaskCompletion(taskId) {
    const target = state.tasks.find((item) => item.id === taskId);
    if (!target) {
      return;
    }
    target.completed = !target.completed;
    saveTasksToStorage();
    render();
    announce(
      target.completed
        ? `Marked "${target.title}" as completed.`
        : `Reopened "${target.title}" as pending.`,
      false
    );
  }

  function deleteTask(taskId) {
    const target = state.tasks.find((item) => item.id === taskId);
    state.tasks = state.tasks.filter((item) => item.id !== taskId);
    if (elements.editingTaskId.value === taskId) {
      resetFormToCreateMode();
    }
    saveTasksToStorage();
    render();
    if (target) {
      announce(`Deleted task "${target.title}".`, false);
    }
  }

  function loadSyntheticSampleTasks() {
    const sampleTasks = [
      {
        id: "demo-task-1",
        title: "Verify SQL Library Database Constraints (Sample)",
        module: "Database Systems",
        priority: "high",
        deadline: offsetDateIso(-2),
        notes: "Synthetic sample overdue task demonstrating overdue alert detection.",
        completed: false,
        createdAt: new Date().toISOString()
      },
      {
        id: "demo-task-2",
        title: "Run Python Inventory Unit Tests (Sample)",
        module: "Software Engineering",
        priority: "high",
        deadline: offsetDateIso(2),
        notes: "Synthetic sample pending task checking unittest suite output.",
        completed: false,
        createdAt: new Date().toISOString()
      },
      {
        id: "demo-task-3",
        title: "Review WCAG 2.2 Keyboard Focus Indicators (Sample)",
        module: "Web Development",
        priority: "medium",
        deadline: offsetDateIso(5),
        notes: "Synthetic sample task verifying tab order across dashboard controls.",
        completed: false,
        createdAt: new Date().toISOString()
      },
      {
        id: "demo-task-4",
        title: "Draft LaTeX CV Technical Skills Section (Sample)",
        module: "Career Preparation",
        priority: "low",
        deadline: offsetDateIso(-4),
        notes: "Synthetic sample completed task contributing to completion statistics.",
        completed: true,
        createdAt: new Date().toISOString()
      }
    ];

    const existingIds = new Set(state.tasks.map((t) => t.id));
    let added = 0;
    sampleTasks.forEach((sample) => {
      if (!existingIds.has(sample.id)) {
        state.tasks.push(sample);
        added += 1;
      }
    });

    saveTasksToStorage();
    render();
    announce(
      added > 0
        ? `Loaded ${added} synthetic sample tasks.`
        : "All synthetic sample tasks are already present.",
      false
    );
  }

  function bindEvents() {
    elements.themeToggle.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      applyTheme(current === "dark" ? "light" : "dark");
    });

    elements.loadDemoBtn.addEventListener("click", loadSyntheticSampleTasks);

    elements.taskForm.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!validateFormInput()) {
        announce("Please correct the highlighted form fields.", true);
        return;
      }

      const title = elements.titleInput.value.trim();
      const moduleName = elements.moduleInput.value.trim();
      const priority = elements.prioritySelect.value;
      const deadline = elements.deadlineInput.value;
      const notes = elements.notesInput.value.trim();
      const editId = elements.editingTaskId.value;

      if (editId) {
        const existing = state.tasks.find((item) => item.id === editId);
        if (existing) {
          existing.title = title;
          existing.module = moduleName;
          existing.priority = priority;
          existing.deadline = deadline;
          existing.notes = notes;
          saveTasksToStorage();
          resetFormToCreateMode();
          render();
          announce(`Updated task "${existing.title}".`, false);
        }
      } else {
        const newTask = {
          id: generateTaskId(),
          title,
          module: moduleName,
          priority,
          deadline,
          notes,
          completed: false,
          createdAt: new Date().toISOString()
        };
        state.tasks.push(newTask);
        saveTasksToStorage();
        resetFormToCreateMode();
        render();
        announce(`Added task "${newTask.title}".`, false);
      }
    });

    elements.cancelEditBtn.addEventListener("click", () => {
      resetFormToCreateMode();
      announce("Task edit cancelled.", false);
    });

    elements.searchInput.addEventListener("input", (event) => {
      state.search = event.target.value;
      render();
    });

    elements.filterButtons.forEach((button) => {
      button.addEventListener("click", () => {
        state.filter = button.dataset.filter || "all";
        elements.filterButtons.forEach((btn) => {
          const isActive = btn === button;
          btn.classList.toggle("active", isActive);
          btn.setAttribute("aria-pressed", String(isActive));
        });
        render();
      });
    });

    elements.sortSelect.addEventListener("change", (event) => {
      state.sortBy = event.target.value;
      render();
    });

    elements.clearCompletedBtn.addEventListener("click", () => {
      const completedCount = state.tasks.filter((t) => t.completed).length;
      if (completedCount === 0) {
        return;
      }
      openConfirmDialog(
        "Clear Completed Tasks",
        `Remove all ${completedCount} completed task(s) from local storage?`,
        "Clear Completed",
        () => {
          state.tasks = state.tasks.filter((t) => !t.completed);
          saveTasksToStorage();
          render();
          announce(`Removed ${completedCount} completed task(s).`, false);
        }
      );
    });

    elements.confirmCancelBtn.addEventListener("click", closeConfirmDialog);
    elements.confirmProceedBtn.addEventListener("click", () => {
      const action = state.pendingConfirmAction;
      closeConfirmDialog();
      if (typeof action === "function") {
        action();
      }
    });
    elements.confirmDialog.addEventListener("cancel", () => {
      state.pendingConfirmAction = null;
    });
  }

  function init() {
    initTheme();
    state.tasks = loadTasksFromStorage();
    elements.deadlineInput.value = offsetDateIso(3);
    bindEvents();
    render();
  }

  init();
})();
