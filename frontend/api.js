const TOKEN_KEY = 'oracle.session';
const API_BASE = (window.ORACLE_API_BASE || localStorage.getItem('oracle.apiBase') || (location.hostname === 'localhost' || location.hostname === '127.0.0.1' ? 'http://localhost:8000' : location.origin)).replace(/\/$/, '');

export class ApiError extends Error {
  constructor(status, message, data = null) { super(message); this.name = 'ApiError'; this.status = status; this.data = data; }
}

export const getToken = () => sessionStorage.getItem(TOKEN_KEY);
export function setToken(value) {
  if (value) sessionStorage.setItem(TOKEN_KEY, value);
  else sessionStorage.removeItem(TOKEN_KEY);
}

export async function request(path, { method = 'GET', body, file, signal } = {}) {
  const headers = {};
  if (getToken()) headers.Authorization = `Bearer ${getToken()}`;
  if (body !== undefined && !file) headers['Content-Type'] = 'application/json';
  const form = file ? new FormData() : undefined;
  if (file) form.append('file', file);
  let response;
  try {
    response = await fetch(`${API_BASE}/api/v1${path}`, {
      method,
      headers,
      body: file ? form : body === undefined ? undefined : JSON.stringify(body),
      signal,
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new ApiError(0, 'The Oracle server could not be reached. Check the backend and API address.');
  }
  if (response.status === 204) return null;
  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('json') ? await response.json() : await response.text();
  if (!response.ok) {
    if (response.status === 401 && getToken()) setToken(null);
    let message = typeof data === 'object' && data?.detail ? String(data.detail) : `Request failed (${response.status})`;
    if (response.status === 422 && Array.isArray(data?.errors)) message = data.errors.map((e) => `${e.loc?.at(-1) || 'field'}: ${e.msg}`).join('; ');
    throw new ApiError(response.status, message, data);
  }
  return data;
}

export const api = {
  get: (path, options) => request(path, options),
  post: (path, body, options = {}) => request(path, { ...options, method: 'POST', body }),
  put: (path, body) => request(path, { method: 'PUT', body }),
  patch: (path, body) => request(path, { method: 'PATCH', body }),
  del: (path) => request(path, { method: 'DELETE' }),
  upload: (path, file) => request(path, { method: 'POST', file }),
};

export const safeApiBase = API_BASE;
