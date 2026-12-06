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

test('api client supports authenticated blob download and timeout options', async () => {
  const fs = await import('node:fs');
  const apiCode = fs.readFileSync(new URL('../api.js', import.meta.url), 'utf8');
  assert.match(apiCode, /export async function downloadBlob/);
  assert.match(apiCode, /Authorization/);
  assert.match(apiCode, /AbortController/);

  const appCode = fs.readFileSync(new URL('../app.js', import.meta.url), 'utf8');
  assert.match(appCode, /data-source-mode/);
  assert.match(appCode, /cancelFixJob/);
  assert.match(appCode, /downloadProject/);
  assert.match(appCode, /renderSvgBars/);
  assert.match(appCode, /_resetProjectViewState/);
  assert.match(appCode, /Baseline recorded/);
  assert.match(appCode, /retry-diagnostics/);
  assert.match(appCode, /repair-sandbox/);
  assert.match(appCode, /\/system\/sandbox\/diagnostics/);
  assert.match(appCode, /\/system\/sandbox\/repair/);
  assert.match(appCode, /site-header/);
  assert.match(appCode, /header-hidden/);
  assert.match(appCode, /_initHeaderScroll/);
  assert.match(appCode, /How Test Execution Works/);
  assert.match(appCode, /Supabase PostgreSQL/);
  assert.match(appCode, /Framework not detected/);
  assert.match(appCode, /generateTestPlan/);
  assert.match(appCode, /updateCaseDecision/);
  assert.match(appCode, /updateImprovementStatus/);
  assert.match(appCode, /\/improvements/);
  assert.match(appCode, /\/test-plans\/generate/);
  assert.match(appCode, /Change Source/);
  assert.match(appCode, /Connect &amp; Import/);
  assert.match(appCode, /Don't have a GitHub URL\? Upload ZIP instead\./);
  assert.doesNotMatch(appCode, /create-demo/);
  assert.doesNotMatch(appCode, /\/demo\/project/);
  assert.doesNotMatch(appCode, /gpt-4o-mini/);
  assert.doesNotMatch(appCode, /gemini-3\.8-flash/);

  const cssCode = fs.readFileSync(new URL('../styles.css', import.meta.url), 'utf8');
  assert.match(cssCode, /scrollbar-width:\s*none/);
  assert.match(cssCode, /\.site-header\.header-hidden/);
});
