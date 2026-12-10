//This is here the backend and front end essentially meet, basically the front makes a request to the backend and the bacekdn responds with the data.
const BASE_URL = process.env.EXPO_PUBLIC_API_URL || "http://10.0.2.2:5000"; //adress for accessing locally run backend from the android emulator
const TIMEOUT_MS = 8000;

export async function request(path, options = {}) { //request function to send requests to the backend
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(BASE_URL + path, { //this is the function that makes the request to the backend
      headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      ...options,
    });
    const data = await response.json(); // my favorite part: the json data from the backend converts to a js object so that the fron end can use it.
    if (!response.ok) {
      throw new Error(data.error || "Request failed"); //if no error showed then show request failed//
    }
    return data;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("The server took too long to respond"); //
    }
    throw error;
  } finally {
    clearTimeout(timer);
  }
}
//this is the line I'll explain is my presentation: I used get and psot methods to request and send data from and to the backend
export const get = (path) => request(path);
export const post = (path, body) =>
  request(path, { method: "POST", body: JSON.stringify(body) });
export const checkHealth = () => get("/health");