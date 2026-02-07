# AI Book Writer

A production-grade AI-powered book writing studio with a secure backend proxy, offline-ready PWA frontend, and IndexedDB autosave storage.

## Features

- Unlimited books and chapters stored locally in IndexedDB.
- Autosave every 500ms with session restore.
- AI writing tools (generate, continue, rewrite, expand) through a secure backend proxy.
- Export to TXT and DOCX.
- Installable PWA with offline caching.

## Project Structure

```
ai-book-writer/
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   ├── api.js
│   ├── db.js
│   ├── editor.js
│   ├── ui.js
│   ├── export.js
│   ├── manifest.json
│   └── sw.js
├── backend/
│   ├── server.js
│   ├── package.json
│   └── .env.example
└── README.md
```

## Local Development

### Backend

1. Navigate to the backend folder:
   ```bash
   cd ai-book-writer/backend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Create an `.env` file:
   ```bash
   cp .env.example .env
   ```
4. Add your OpenAI API key in `.env`:
   ```env
   OPENAI_API_KEY=your_api_key_here
   PORT=3000
   ```
5. Start the server:
   ```bash
   npm start
   ```

### Frontend

Serve the frontend with a static server (required for service workers):

```bash
cd ai-book-writer/frontend
npx serve .
```

Update the **Backend URL** field in the UI to `http://localhost:3000` if you are running locally.

## Deployment

### Deploy Backend to Render

1. Push the repository to GitHub.
2. In Render, create a new **Web Service** from the repo.
3. Set the root directory to `ai-book-writer/backend`.
4. Build command:
   ```bash
   npm install
   ```
5. Start command:
   ```bash
   npm start
   ```
6. Add environment variables in Render:
   - `OPENAI_API_KEY` → your key
   - `PORT` → `3000` (Render sets `PORT` automatically; keep as fallback)

Render will provide a public URL like `https://your-service.onrender.com`.

### Deploy Frontend to GitHub Pages

1. Ensure the frontend lives in `ai-book-writer/frontend`.
2. In GitHub, go to **Settings → Pages**.
3. Set the source to the `main` branch and `/ai-book-writer/frontend` directory.
4. Save and wait for the deployment URL.

### Connect Frontend to Backend

1. Open the deployed frontend URL.
2. In the **Backend URL** field, enter your Render URL (e.g. `https://your-service.onrender.com`).
3. The setting is stored in IndexedDB for future sessions.

## PWA Installation

- On desktop: open the site in Chrome/Edge and click the install icon in the address bar.
- On mobile: open in Chrome/Safari, then **Add to Home Screen**.
- The app will work offline for cached assets and stored content.

## Security Notes

- The OpenAI API key is stored **only** in backend environment variables.
- The frontend never exposes API secrets and communicates only with the backend proxy.
