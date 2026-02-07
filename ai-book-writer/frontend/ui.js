export function renderList({ element, items, activeId, onSelect }) {
  element.innerHTML = "";
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item.title || "Untitled";
    li.dataset.id = item.id;
    if (item.id === activeId) {
      li.classList.add("active");
    }
    li.addEventListener("click", () => onSelect(item.id));
    element.appendChild(li);
  });
}

export function setAutosaveStatus({ saving, text }) {
  const dot = document.getElementById("autosave-dot");
  const label = document.getElementById("autosave-text");
  dot.style.background = saving ? "#00ffe0" : "#9aa2b1";
  label.textContent = text;
}

export function setAiStatus(message, isError = false) {
  const el = document.getElementById("ai-status");
  el.textContent = message;
  el.style.color = isError ? "#ff5d5d" : "#9aa2b1";
}

export function wordCount(text = "") {
  return text
    .trim()
    .split(/\s+/)
    .filter(Boolean).length;
}
