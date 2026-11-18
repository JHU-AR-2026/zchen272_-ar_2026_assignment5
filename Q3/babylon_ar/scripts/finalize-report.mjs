import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const read = name => JSON.parse(fs.readFileSync(`../validation/${name}`, 'utf8').replace(/^\uFEFF/, ''));
const protectedFiles = read('protected_files_sha256.json');
const protection = protectedFiles.map(file => {
  const actual = crypto.createHash('sha256').update(fs.readFileSync(file.Path)).digest('hex');
  assert.equal(actual, file.Hash.toLowerCase(), `Protected file changed: ${file.Path}`);
  return { path: file.Path, sha256: actual, unchanged: true };
});
const browser = read('browser-test-results.json');
assert.equal(browser.stats.unexpected, 0); assert.equal(browser.stats.expected, 3); assert.equal(browser.errors.length, 0);
const metrics = read('animation-validation.json');
assert.equal(metrics.javascriptErrors.length, 0);
const versions = { node: process.version, npm: '9.7.2', platform: process.platform, packages: {} };
for (const name of ['@babylonjs/core', '@babylonjs/loaders', 'vite', '@playwright/test']) versions.packages[name] = JSON.parse(fs.readFileSync(`node_modules/${name}/package.json`)).version;
fs.writeFileSync('../validation/installed-versions.json', JSON.stringify(versions, null, 2));
const report = {
  generatedAtUTC: new Date().toISOString(),
  desktop: 'PASS - actual browser GLB playback, controls, production build and error handling',
  arImplementation: 'IMPLEMENTED - real immersive-ar entry, transparent rendering, XR camera and button handlers; synthetic software tests pass',
  actualBrowserARSupport: metrics.browser.xrStatus,
  physicalHeadset: 'NOT TESTED', physicalControllerInput: 'NOT TESTED',
  arDemoRecording: 'NOT CREATED - genuine headset recording required; see Q3/demo/RECORDING.md',
  publishedOrUploaded: false,
  protectedFiles: protection, browserTestStats: browser.stats,
  evidence: ['animation-validation.json', 'glb-structure.json', 'browser-test-results.json', 'controller-unit-tests.log', 'xr-synthetic-validation.json', 'production-build.log', 'desktop-preview.png'],
};
fs.writeFileSync('../validation/final-validation-report.json', JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
