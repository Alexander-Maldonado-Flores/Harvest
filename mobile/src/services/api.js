const BASE_URL = process.env.EXPO_PUBLIC_API_URL || "http://10.0.2.2:5000";
const TIMEOUT_MS = 8000;

export async function request(path, options = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(BASE_URL + path, {
      headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      ...options,
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Request failed"); //if emppty then show request failed//
    }
    return data;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("The server took too long to respond");
    }
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

export const get = (path) => request(path);
export const post = (path, body) =>
  request(path, { method: "POST", body: JSON.stringify(body) });
export const checkHealth = () => get("/health");