const TOKEN_KEY = 'oracle.session';
const API_BASE = (window.ORACLE_API_BASE || localStorage.getItem('oracle.apiBase') || (location.hostname === 'localhost' || location.hostname === '127.0.0.1' ? 'http://localhost:8000' : location.origin)).replace(/\/$/, '');
const GET_CACHE_TTL_MS = 15000;
const _getCache = new Map();
const _inflightGets = new Map();

export function clearApiCache(prefix = '') {
  if (!prefix) {
    _getCache.clear();
    return;
  }
  for (const k of _getCache.keys()) {
    if (k.startsWith(prefix)) _getCache.delete(k);
  }
}

export class ApiError extends Error {
  constructor(status, message, data = null) { super(message); this.name = 'ApiError'; this.status = status; this.data = data; }
}

export const getToken = () => sessionStorage.getItem(TOKEN_KEY);
export function setToken(value) {
  clearApiCache();
  if (value) sessionStorage.setItem(TOKEN_KEY, value);
  else sessionStorage.removeItem(TOKEN_KEY);
}

export async function request(path, { method = 'GET', body, file, signal, timeoutMs = 45000 } = {}) {
  const headers = {};
  if (getToken()) headers.Authorization = `Bearer ${getToken()}`;
  if (body !== undefined && !file) headers['Content-Type'] = 'application/json';
  const form = file ? new FormData() : undefined;
  if (file) form.append('file', file);
  const controller = new AbortController();
  const timer = timeoutMs > 0 ? setTimeout(() => controller.abort(new Error('timeout')), timeoutMs) : null;
  if (signal) {
    if (signal.aborted) controller.abort(signal.reason);
    else signal.addEventListener('abort', () => controller.abort(signal.reason), { once: true });
  }
  let response;
  try {
    response = await fetch(`${API_BASE}/api/v1${path}`, {
      method,
      headers,
      body: file ? form : body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });
  } catch (error) {
    if (timer) clearTimeout(timer);
    if (error.name === 'AbortError' || controller.signal.aborted) {
      if (controller.signal.reason?.message === 'timeout') {
        throw new ApiError(408, 'The request timed out. The server is still reachable — please try again.');
      }
      throw error;
    }
    throw new ApiError(0, 'The Oracle server could not be reached. Check the backend and API address.');
  } finally {
    if (timer) clearTimeout(timer);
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

export async function downloadBlob(path, fallbackFilename = 'project.zip') {
  const headers = {};
  if (getToken()) headers.Authorization = `Bearer ${getToken()}`;
  let response;
  try {
    response = await fetch(`${API_BASE}/api/v1${path}`, { method: 'GET', headers });
  } catch {
    throw new ApiError(0, 'The Oracle server could not be reached. Check the backend and API address.');
  }
  if (!response.ok) {
    if (response.status === 401 && getToken()) setToken(null);
    const contentType = response.headers.get('content-type') || '';
    const data = contentType.includes('json') ? await response.json().catch(() => null) : null;
    const msg = data?.detail ? String(data.detail) : `Download failed (${response.status})`;
    throw new ApiError(response.status, msg, data);
  }
  const disp = response.headers.get('content-disposition') || '';
  const match = disp.match(/filename="?([^";\n]+)"?/i);
  const filename = match?.[1] || fallbackFilename;
  const blob = await response.blob();
  return { blob, filename };
}

export const api = {
  get: (path, options = {}) => {
    const cacheKey = `${getToken() || ''}:${path}`;
    if (!options.fresh) {
      const hit = _getCache.get(cacheKey);
      if (hit && Date.now() - hit.ts < GET_CACHE_TTL_MS) {
        return Promise.resolve(hit.data);
      }
      if (!options.signal && _inflightGets.has(cacheKey)) {
        return _inflightGets.get(cacheKey);
      }
    }
    const p = request(path, options).then((data) => {
      _getCache.set(cacheKey, { data, ts: Date.now() });
      return data;
    });
    if (!options.signal && !options.fresh) {
      _inflightGets.set(cacheKey, p);
      p.finally(() => _inflightGets.delete(cacheKey));
    }
    return p;
  },
  post: async (path, body, options = {}) => {
    const res = await request(path, { ...options, method: 'POST', body });
    clearApiCache();
    return res;
  },
  put: async (path, body) => {
    const res = await request(path, { method: 'PUT', body });
    clearApiCache();
    return res;
  },
  patch: async (path, body) => {
    const res = await request(path, { method: 'PATCH', body });
    clearApiCache();
    return res;
  },
  del: async (path) => {
    const res = await request(path, { method: 'DELETE' });
    clearApiCache();
    return res;
  },
  upload: async (path, file) => {
    const res = await request(path, { method: 'POST', file, timeoutMs: 120000 });
    clearApiCache();
    return res;
  },
  download: (path, fallbackFilename) => downloadBlob(path, fallbackFilename),
  clearCache: clearApiCache,
};

export const safeApiBase = API_BASE;
