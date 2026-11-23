import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { setTimeout as delay } from 'node:timers/promises';

test('static server serves the app shell and deep client routes', async (t) => {
  const port = 17000 + Math.floor(Math.random() * 10000);
  const server = spawn(process.execPath, ['server.js'], { cwd: new URL('..', import.meta.url), env: { ...process.env, PORT: String(port), VITE_API_BASE_URL: 'http://api.example.test' }, stdio: 'ignore' });
  t.after(() => server.kill());
  let ready = false;
  for (let i = 0; i < 35; i++) {
    try { await fetch(`http://127.0.0.1:${port}/`); ready = true; break; } catch { await delay(100); }
  }
  assert.equal(ready, true, 'server should start');
  const [home, route, script, missing, privateFile, serverSource, packageMetadata] = await Promise.all([
    fetch(`http://127.0.0.1:${port}/`),
    fetch(`http://127.0.0.1:${port}/app/analysis`),
    fetch(`http://127.0.0.1:${port}/app.js`),
    fetch(`http://127.0.0.1:${port}/missing.js`),
    fetch(`http://127.0.0.1:${port}/.env`),
    fetch(`http://127.0.0.1:${port}/server.js`),
    fetch(`http://127.0.0.1:${port}/package.json`),
  ]);
  assert.equal(home.status, 200);
  assert.match(await home.text(), /window\.ORACLE_API_BASE="http:\/\/api\.example\.test"/);
  assert.equal(route.status, 200);
  assert.match(await route.text(), /PROJECT ORACLE/);
  assert.equal(script.status, 200);
  assert.match(script.headers.get('content-type'), /javascript/);
  assert.equal(missing.status, 404);
  assert.equal(privateFile.status, 404);
  assert.equal(serverSource.status, 404);
  assert.equal(packageMetadata.status, 404);
});
