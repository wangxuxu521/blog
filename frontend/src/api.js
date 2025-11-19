import axios from "axios";

// Vite exposes env vars starting with VITE_ via import.meta.env
// Use `VITE_API_BASE` to control the API base URL. If not provided, default to '/api'
const API_BASE =
  (import.meta.env && import.meta.env.VITE_API_BASE) ||
  // fallback for older bundlers or runtime
  (typeof process !== "undefined" &&
    process.env &&
    process.env.VITE_API_BASE) ||
  "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  // You can add other defaults here (timeout, headers, etc.)
});

export default api;
