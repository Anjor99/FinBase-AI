const configuredUrl = import.meta.env.VITE_API_BASE_URL;

if (!configuredUrl) {
  throw new Error("VITE_API_BASE_URL is not configured.");
}

export const API_BASE_URL = configuredUrl.replace(/\/+$/, "");