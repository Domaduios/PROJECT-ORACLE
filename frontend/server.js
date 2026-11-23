import { createServer } from 'node:http';
import { createReadStream, readFileSync, statSync } from 'node:fs';
import { extname, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(fileURLToPath(new URL('.', import.meta.url)));
const port = Number(process.env.PORT || 5173);
const apiBase = process.env.ORACLE_API_BASE_URL || process.env.ORACLE_API_BASE || process.env.VITE_API_BASE_URL;
const publicFiles = new Set(['app.js', 'api.js', 'styles.css', 'oracle.svg']);
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon' };

createServer((req, res) => {
  const pathname = decodeURIComponent(new URL(req.url || '/', 'http://localhost').pathname);
  if (pathname.split('/').some((part) => part.startsWith('.') || part === 'node_modules')) {
    res.writeHead(404).end('Not found');
    return;
  }
  if (extname(pathname) && !publicFiles.has(pathname.slice(1))) {
    res.writeHead(404).end('Not found');
    return;
  }
  let target = resolve(root, `.${pathname}`);
  if (target !== root && !target.startsWith(root + sep)) {
    res.writeHead(400).end('Bad request');
    return;
  }
  try {
    if (!statSync(target).isFile()) target = resolve(root, 'index.html');
  } catch {
    // Client-side routes resolve to the application shell; missing assets stay 404.
    if (extname(pathname)) {
      res.writeHead(404).end('Not found');
      return;
    }
    target = resolve(root, 'index.html');
  }
  res.writeHead(200, { 'Content-Type': types[extname(target)] || 'application/octet-stream', 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff' });
  if (target === resolve(root, 'index.html') && apiBase) {
    const config = `<script>window.ORACLE_API_BASE=${JSON.stringify(apiBase.replace(/\/$/, '')).replace(/</g, '\\u003c')};</script>`;
    res.end(readFileSync(target, 'utf8').replace('</head>', `${config}</head>`));
    return;
  }
  createReadStream(target).pipe(res);
}).listen(port, '0.0.0.0', () => console.log(`PROJECT ORACLE frontend ready at http://localhost:${port}`));
