import { API_BASE_URL } from "../config";

export function getDocumentUrl(documentName, page = 1) {
  return `${API_BASE_URL}/api/documents/${encodeURIComponent(
    documentName
  )}#page=${page}`;
}