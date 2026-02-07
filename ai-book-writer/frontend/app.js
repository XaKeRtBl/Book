import { add, getAll, getAllByIndex, remove, putSetting, getSetting } from "./db.js";
import { renderList, setAiStatus } from "./ui.js";
import { Editor } from "./editor.js";
import { generateText } from "./api.js";
import { exportTxt, exportDocx } from "./export.js";

const booksList = document.getElementById("books-list");
const chaptersList = document.getElementById("chapters-list");
const addBookButton = document.getElementById("add-book");
const deleteBookButton = document.getElementById("delete-book");
const addChapterButton = document.getElementById("add-chapter");
const deleteChapterButton = document.getElementById("delete-chapter");
const chapterWordsEl = document.getElementById("chapter-words");
const totalWordsEl = document.getElementById("total-words");
const promptInput = document.getElementById("ai-prompt");
const apiBaseInput = document.getElementById("api-base");

const editor = new Editor({
  onChapterSaved: () => refreshChapters(),
  onStatsUpdated: ({ chapterWords, totalWords }) => {
    chapterWordsEl.textContent = chapterWords;
    totalWordsEl.textContent = totalWords;
  },
});

let books = [];
let chapters = [];

async function init() {
  await editor.restoreLastSession();
  await loadSettings();
  await refreshBooks();

  if (!editor.currentBookId && books.length) {
    editor.currentBookId = books[0].id;
  }

  if (editor.currentBookId) {
    await refreshChapters();
  }

  if (editor.currentChapterId) {
    await editor.loadChapter(editor.currentChapterId, editor.currentBookId);
  }

  if (!books.length) {
    await createBook();
  }

  registerServiceWorker();
}

async function loadSettings() {
  const apiBase = await getSetting("apiBase");
  if (apiBase) {
    apiBaseInput.value = apiBase;
  }

  apiBaseInput.addEventListener("change", async (event) => {
    await putSetting("apiBase", event.target.value.trim());
  });
}

async function refreshBooks() {
  books = await getAll("books");
  renderList({
    element: booksList,
    items: books,
    activeId: editor.currentBookId,
    onSelect: async (id) => {
      editor.currentBookId = id;
      await putSetting("lastBookId", id);
      await refreshBooks();
      await refreshChapters();
    },
  });
}

async function refreshChapters() {
  if (!editor.currentBookId) return;
  chapters = await getAllByIndex("chapters", "bookId", editor.currentBookId);
  renderList({
    element: chaptersList,
    items: chapters,
    activeId: editor.currentChapterId,
    onSelect: async (id) => {
      editor.currentChapterId = id;
      await putSetting("lastChapterId", id);
      await editor.loadChapter(id, editor.currentBookId);
      await refreshChapters();
    },
  });
  await editor.updateStats();
}

async function createBook() {
  const now = new Date().toISOString();
  const id = await add("books", {
    title: `Book ${books.length + 1}`,
    createdAt: now,
    updatedAt: now,
  });
  editor.currentBookId = id;
  await putSetting("lastBookId", id);
  await refreshBooks();
  await createChapter();
}

async function createChapter() {
  if (!editor.currentBookId) return;
  const id = await editor.createChapter(editor.currentBookId);
  editor.currentChapterId = id;
  await putSetting("lastChapterId", id);
  await refreshChapters();
  await editor.loadChapter(id, editor.currentBookId);
}

addBookButton.addEventListener("click", createBook);
addChapterButton.addEventListener("click", createChapter);

deleteBookButton.addEventListener("click", async () => {
  if (!editor.currentBookId) return;
  const targetId = editor.currentBookId;
  const chapterIds = chapters.map((chapter) => chapter.id);
  await Promise.all(chapterIds.map((id) => remove("chapters", id)));
  await remove("books", targetId);
  editor.currentBookId = null;
  editor.currentChapterId = null;
  await refreshBooks();
  await refreshChapters();
  if (!books.length) {
    await createBook();
  }
});

deleteChapterButton.addEventListener("click", async () => {
  if (!editor.currentChapterId) return;
  const targetId = editor.currentChapterId;
  await remove("chapters", targetId);
  editor.currentChapterId = null;
  await refreshChapters();
  const next = chapters.find((chapter) => chapter.id !== targetId);
  if (next) {
    editor.currentChapterId = next.id;
    await editor.loadChapter(next.id, editor.currentBookId);
  }
});

const aiButtons = document.querySelectorAll("[data-action]");
aiButtons.forEach((button) => {
  button.addEventListener("click", async () => {
    const type = button.dataset.action;
    const prompt = promptInput.value.trim();
    try {
      setAiStatus("Working...");
      const message = buildPrompt({
        prompt,
        type,
        chapterTitle: document.getElementById("chapter-title").value,
        chapterContent: editor.getContent(),
      });
      const result = await generateText({ prompt: message, type });
      if (type === "rewrite") {
        editor.setContent(result.text);
      } else {
        editor.setContent(`${editor.getContent()}\n\n${result.text}`.trim());
      }
      setAiStatus("Completed");
    } catch (error) {
      setAiStatus(error.message || "Failed", true);
    }
  });
});

function buildPrompt({ prompt, type, chapterTitle, chapterContent }) {
  const basePrompt = prompt || "Write a compelling chapter.";
  const context = `Title: ${chapterTitle || "Untitled"}\nContent: ${chapterContent}`;
  switch (type) {
    case "continue":
      return `${basePrompt}\nContinue this chapter in the same voice.\n${context}`;
    case "rewrite":
      return `${basePrompt}\nRewrite the following chapter with improved clarity.\n${context}`;
    case "expand":
      return `${basePrompt}\nExpand the following chapter with more detail and dialogue.\n${context}`;
    default:
      return `${basePrompt}\n${context}`;
  }
}

const exportTxtButton = document.getElementById("export-txt");
const exportDocxButton = document.getElementById("export-docx");

exportTxtButton.addEventListener("click", async () => {
  const book = books.find((item) => item.id === editor.currentBookId);
  const chapterData = await getAllByIndex("chapters", "bookId", editor.currentBookId);
  exportTxt({ title: book?.title || "Book", chapters: chapterData });
});

exportDocxButton.addEventListener("click", async () => {
  const book = books.find((item) => item.id === editor.currentBookId);
  const chapterData = await getAllByIndex("chapters", "bookId", editor.currentBookId);
  exportDocx({ title: book?.title || "Book", chapters: chapterData });
});

function registerServiceWorker() {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
}

init();
