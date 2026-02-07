import { put, add, getByKey, getAllByIndex, putSetting, getSetting } from "./db.js";
import { setAutosaveStatus, wordCount } from "./ui.js";

const AUTOSAVE_INTERVAL = 500;

export class Editor {
  constructor({ onChapterSaved, onStatsUpdated }) {
    this.onChapterSaved = onChapterSaved;
    this.onStatsUpdated = onStatsUpdated;
    this.currentBookId = null;
    this.currentChapterId = null;
    this.isDirty = false;
    this.lastSavedAt = null;

    this.titleInput = document.getElementById("chapter-title");
    this.contentInput = document.getElementById("chapter-content");

    this.titleInput.addEventListener("input", () => this.markDirty());
    this.contentInput.addEventListener("input", () => {
      this.markDirty();
      this.updateStats();
    });

    setInterval(() => this.autosave(), AUTOSAVE_INTERVAL);
  }

  async loadChapter(chapterId, bookId) {
    this.currentBookId = bookId;
    this.currentChapterId = chapterId;

    if (!chapterId) {
      this.titleInput.value = "";
      this.contentInput.value = "";
      this.isDirty = false;
      this.updateStats();
      return;
    }

    const chapter = await getByKey("chapters", chapterId);
    this.titleInput.value = chapter?.title || "";
    this.contentInput.value = chapter?.content || "";
    this.isDirty = false;
    this.updateStats();
  }

  async createChapter(bookId) {
    const now = new Date().toISOString();
    const chapterId = await add("chapters", {
      bookId,
      title: "New Chapter",
      content: "",
      createdAt: now,
      updatedAt: now,
    });
    return chapterId;
  }

  async saveCurrent() {
    if (!this.currentChapterId) return;

    const now = new Date().toISOString();
    await put("chapters", {
      id: this.currentChapterId,
      bookId: this.currentBookId,
      title: this.titleInput.value.trim() || "Untitled Chapter",
      content: this.contentInput.value,
      createdAt: now,
      updatedAt: now,
    });

    this.lastSavedAt = now;
    this.isDirty = false;
    setAutosaveStatus({ saving: false, text: "Saved" });

    if (this.onChapterSaved) {
      this.onChapterSaved();
    }
  }

  async autosave() {
    if (!this.currentChapterId) return;
    if (!this.isDirty) return;

    setAutosaveStatus({ saving: true, text: "Saving..." });
    await this.saveCurrent();
  }

  markDirty() {
    if (!this.currentChapterId) return;
    this.isDirty = true;
    setAutosaveStatus({ saving: true, text: "Editing..." });
  }

  async updateStats() {
    const chapterWords = wordCount(this.contentInput.value);
    const chapters = this.currentBookId
      ? await getAllByIndex("chapters", "bookId", this.currentBookId)
      : [];

    const totalWords = chapters.reduce((sum, chapter) => sum + wordCount(chapter.content || ""), 0);
    if (this.onStatsUpdated) {
      this.onStatsUpdated({ chapterWords, totalWords });
    }
  }

  getContent() {
    return this.contentInput.value;
  }

  setContent(content) {
    this.contentInput.value = content;
    this.markDirty();
    this.updateStats();
  }

  async restoreLastSession() {
    const lastBookId = await getSetting("lastBookId");
    const lastChapterId = await getSetting("lastChapterId");
    if (lastBookId) {
      this.currentBookId = lastBookId;
    }
    if (lastChapterId) {
      this.currentChapterId = lastChapterId;
    }
  }

  async persistSession() {
    if (this.currentBookId) {
      await putSetting("lastBookId", this.currentBookId);
    }
    if (this.currentChapterId) {
      await putSetting("lastChapterId", this.currentChapterId);
    }
  }
}
