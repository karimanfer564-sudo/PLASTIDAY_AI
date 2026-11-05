/* Vérification facultative de l'interface avec un vrai serveur et de vrais poids.
 * Prérequis : Node.js, npm install --no-save playwright, npx playwright install chromium.
 * Python : PLASTIDAY_PYTHON, sinon l'environnement .venv du projet.
 * Image générale connue : variable PLASTIDAY_TEST_IMAGE (par exemple assets/bus.jpg d'Ultralytics).
 * Aucun résultat d'inférence n'est simulé dans ce script.
 */
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const assert = require('assert/strict');

const root = path.resolve(__dirname, '..');
const out = process.env.PLASTIDAY_QA_DIR || path.join(root, 'test-results');
const python = process.env.PLASTIDAY_PYTHON || path.join(root, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python');
const imagePath = process.env.PLASTIDAY_TEST_IMAGE;
if (!imagePath || !fs.existsSync(imagePath)) throw new Error('Définissez PLASTIDAY_TEST_IMAGE avec une image d’objets généraux.');
fs.mkdirSync(out, { recursive: true });
const logfile = fs.openSync(path.join(out, 'ui-server.log'), 'w');
const server = spawn(python, ['-m', 'uvicorn', 'app:app', '--host', '127.0.0.1', '--port', '8000'], { cwd: root, stdio: ['ignore', logfile, logfile] });
const base = 'http://127.0.0.1:8000';
const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
let browser;
const checks = [];
const record = (name) => { checks.push(name); console.log('PASS', name); };

(async () => {
  let health;
  for (let i = 0; i < 120; i++) {
    if (server.exitCode !== null) throw new Error('Le serveur a quitté. Voir ui-server.log.');
    try { const r = await fetch(`${base}/api/health`); if (r.ok) { health = await r.json(); break; } } catch {}
    await pause(250);
  }
  assert(health?.model_loaded, 'Un modèle réel doit être chargé.');
  assert.equal(health.model_kind, 'general', 'Ce scénario vise le modèle général.');
  browser = await chromium.launch({ headless: true, ...(process.env.PLASTIDAY_CHROMIUM ? { executablePath: process.env.PLASTIDAY_CHROMIUM } : {}), args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } });
  const jsErrors = [], external = [];
  page.on('pageerror', (error) => jsErrors.push(error.message));
  page.on('request', (request) => { if (/^https?:/.test(request.url()) && !request.url().startsWith(base)) external.push(request.url()); });
  await page.goto(base);
  await page.waitForFunction(() => document.getElementById('model-name').textContent === 'yolov8n.pt');
  assert(await page.locator('#analyze-button').isDisabled());
  assert(await page.locator('#results-empty').isVisible());
  await page.screenshot({ path: path.join(out, 'interface-desktop.png'), fullPage: true });
  record('Accueil, modèle réel et bouton désactivé sans image');

  await page.locator('#file-input').setInputFiles(imagePath);
  await page.waitForFunction(() => !document.getElementById('analyze-button').disabled);
  assert(await page.locator('#inspection-image').isVisible());
  const pending = page.waitForResponse((response) => response.url().endsWith('/api/inspect') && response.request().method() === 'POST');
  await page.locator('#analyze-button').click();
  await page.locator('#loading-overlay').waitFor({ state: 'visible' });
  assert(await page.locator('#analyze-button').isDisabled());
  const response = await pending;
  assert.equal(response.status(), 200);
  const result = await response.json();
  assert(result.detection_count > 0, 'Choisir une image contenant des objets reconnus.');
  await page.locator('#results-content').waitFor({ state: 'visible' });
  assert.equal(Number(await page.locator('#detection-count').textContent()), result.detection_count);
  assert.equal(await page.locator('#detections-body tr').count(), result.detections.length);
  assert.equal(result.decision.verdict, 'unavailable');
  assert((await page.locator('#verdict-text').textContent()).includes('indisponible'));
  const { annotated_image, ...trace } = result;
  fs.writeFileSync(path.join(out, 'real-inference.json'), JSON.stringify({ health, result: trace }, null, 2));
  await page.screenshot({ path: path.join(out, 'interface-resultat.png'), fullPage: true });
  record('Inférence réelle, chargement, nombre de lignes et verdict indisponible');

  const downloadEvent = page.waitForEvent('download');
  await page.locator('#export-button').click();
  const download = await downloadEvent;
  await download.saveAs(path.join(out, 'export-verifie.json'));
  assert.equal(JSON.parse(fs.readFileSync(path.join(out, 'export-verifie.json'), 'utf8')).inspection_id, result.inspection_id);
  assert(!(JSON.parse(fs.readFileSync(path.join(out, 'export-verifie.json'), 'utf8')).annotated_image));
  await page.locator('#original-tab').click();
  assert.equal(await page.locator('#original-tab').getAttribute('aria-pressed'), 'true');
  await page.locator('#annotated-tab').click();
  assert.equal(await page.locator('#annotated-tab').getAttribute('aria-pressed'), 'true');
  record('Export JSON et bascule originale / détections');

  for (const width of [820, 390]) {
    await page.setViewportSize({ width, height: 980 });
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `Débordement de page à ${width}px`);
    await page.screenshot({ path: path.join(out, `interface-${width}.png`), fullPage: true });
  }
  record('Tablette 820 px et mobile 390 px sans débordement de page');
  await page.setViewportSize({ width: 1440, height: 1100 });

  await page.locator('#confidence').fill('70');
  assert(await page.locator('#results-content').isHidden());
  assert(await page.locator('#export-button').isDisabled());
  assert((await page.locator('#results-empty').textContent()).includes('Seuil modifié'));
  record('Modification de seuil : résultats anciens effacés');

  await page.locator('#remove-button').click();
  assert(await page.locator('#analyze-button').isDisabled());
  assert(await page.locator('#inspection-image').isHidden());
  await page.locator('#file-input').setInputFiles({ name: 'corrompu.png', mimeType: 'image/png', buffer: Buffer.from('corrompu') });
  await page.locator('#error-banner').waitFor({ state: 'visible' });
  assert(await page.locator('#analyze-button').isDisabled());
  record('Retrait et rejet d’un fichier image corrompu');

  const encoded = fs.readFileSync(imagePath).toString('base64');
  await page.evaluate((encoded) => {
    const bytes = Uint8Array.from(atob(encoded), (c) => c.charCodeAt(0));
    const transfer = new DataTransfer();
    transfer.items.add(new File([bytes], 'depot.jpg', { type: 'image/jpeg' }));
    document.getElementById('drop-zone').dispatchEvent(new DragEvent('drop', { bubbles: true, cancelable: true, dataTransfer: transfer }));
  }, encoded);
  await page.waitForFunction(() => !document.getElementById('analyze-button').disabled);
  assert.equal(await page.locator('#file-name').textContent(), 'depot.jpg');
  record('Glisser-déposer : fichier réellement sélectionné');

  await page.locator('#help-button').click();
  assert(await page.locator('#help-dialog').isVisible());
  await page.keyboard.press('Escape');
  assert(await page.locator('#help-dialog').isHidden());
  record('Guide ouvert et fermé au clavier');

  const exit = new Promise((resolve) => server.once('exit', resolve));
  server.kill('SIGTERM');
  await exit;
  await page.locator('#refresh-status').click();
  await page.waitForFunction(() => document.getElementById('backend-status').textContent.includes('inaccessible'));
  assert(await page.locator('#analyze-button').isDisabled());
  assert.equal(jsErrors.length, 0, jsErrors.join('\n'));
  assert.equal(external.length, 0, external.join('\n'));
  record('Arrêt réel du serveur : état hors ligne, aucun appel externe ni erreur JavaScript');
  fs.writeFileSync(path.join(out, 'ui-results.json'), JSON.stringify({ checks, javascript_errors: jsErrors, external_requests: external, browser: await browser.version() }, null, 2));
})().catch((error) => { console.error(error); process.exitCode = 1; })
  .finally(async () => { if (browser) await browser.close(); if (server.exitCode === null) server.kill('SIGTERM'); fs.closeSync(logfile); });
