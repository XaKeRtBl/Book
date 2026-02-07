import { getSetting } from "./db.js";

export async function generateText({ prompt, type }) {
  const apiBase = (await getSetting("apiBase")) || "http://localhost:3000";
  const response = await fetch(`${apiBase}/api/generate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ prompt, type }),
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || "Failed to generate text");
  }

  return response.json();
}
