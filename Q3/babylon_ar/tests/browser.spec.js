import { test, expect } from '@playwright/test';
import fs from 'node:fs/promises';
test('real GLB animations, switching, desktop controls, and XR detection', async ({ page }) => {
  const errors = [], logs = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => logs.push({ type: m.type(), text: m.text() }));
  await page.goto('/');
  await expect(page.locator('#model-status')).toContainText('Loaded', { timeout: 45000 });
  await page.waitForFunction(() => !!window.robotApp);
  const metrics = await page.evaluate(async () => {
    const { diagnostics: d, animations: c } = window.robotApp;
    const check = (condition, label) => { if (!condition) throw new Error(label); };
    const weights = () => d.scene.morphTargetManagers.flatMap(m => Array.from({ length: m.numTargets }, (_, i) => ({ name: m.getTarget(i).name, influence: m.getTarget(i).influence })));
    const state = () => c.rest.map(({ owner, property }) => {
      const value = owner[property]; return value?.asArray ? value.asArray() : value;
    });
    c.resetToNeutral(); d.scene.render(); const neutral = state();
    const result = { ...d.inspect(), facial: {}, hardwareTested: false };
    check(JSON.stringify(d.groups.map(g => g.name).sort()) === JSON.stringify(['Happy', 'Surprised', 'Walk']), 'Three exact animation names');
    for (const name of ['Happy', 'Surprised']) {
      c.play(name); const g = c.groups.get(name); g.pause();
      g.goToFrame(g.from + (g.to - g.from) * 9 / 19); d.scene.render();
      const peak = weights();
      check(peak.some(w => w.name === name && w.influence > .95), `${name} must change real morph target influence`);
      check(peak.filter(w => w.name !== name).every(w => Math.abs(w.influence) < 1e-6), 'Other facial target stays zero');
      result.facial[name] = { peak, targets: g.targetedAnimations.length };
      c.resetToNeutral(); check(JSON.stringify(state()) === JSON.stringify(neutral), `${name} neutral restore`);
    }
    c.playWalk(); const walk = c.groups.get('Walk'); walk.pause(); walk.goToFrame(walk.from); d.scene.render();
    const start = state(); walk.goToFrame(walk.to); d.scene.render(); const end = state();
    const root = walk.targetedAnimations.find(t => t.target.name === 'Root' && t.animation.targetProperty === 'position');
    check(!!root, 'Walk has Root translation');
    const keys = root.animation.getKeys(); const travel = keys.at(-1).value.subtract(keys[0].value);
    check(travel.length() > 1 && Math.abs(travel.y) < .01, 'Walk forward translation');
    check(JSON.stringify(start) !== JSON.stringify(end), 'Evaluated pose changes');
    walk.goToFrame(walk.from + (walk.to - walk.from) * .125); d.scene.render();
    const movingRotations = c.rest.filter(({ property, value, owner }) => property === 'rotationQuaternion' && value?.equals && !value.equals(owner[property]));
    check(movingRotations.length >= 4, 'Arms and legs must rotate');
    const placementBefore = d.placement.position.asArray();
    c.playHappy(); c.resetToNeutral(); d.scene.render();
    check(JSON.stringify(state()) === JSON.stringify(neutral), 'Leaving Walk restores all imported animated transforms');
    check(JSON.stringify(placementBefore) === JSON.stringify(d.placement.position.asArray()), 'AR placement remains separate');
    // Nonzero AR placement survives several switches; this is a transform test, not an XR hardware test.
    d.placement.position.set(2, 0, -3); c.playWalk(); c.playSurprised(); c.resetToNeutral();
    check(d.placement.position.x === 2 && d.placement.position.z === -3, 'Preserves nonzero placement');
    d.placement.position.set(0, 0, 0);
    result.walk = { rootLocalTranslation: travel.asArray(), movingRotations: movingRotations.map(x => x.owner.name), neutralReset: true, placementPreserved: true };
    check(d.scene.clearColor.a === 0, 'Transparent background');
    result.clearAlpha = d.scene.clearColor.a;
    return result;
  });
  for (const action of ['Happy', 'Surprised', 'Walk', 'Neutral']) {
    await page.locator(`[data-action="${action}"]`).click();
    await expect(page.locator('#current-action')).toHaveText(action);
    expect(await page.evaluate(() => window.robotApp.diagnostics.groups.filter(g => g.isPlaying).length)).toBeLessThanOrEqual(1);
  }
  for (const [key, action] of [['1', 'Happy'], ['2', 'Surprised'], ['3', 'Walk'], ['0', 'Neutral'], ['n', 'Happy'], ['p', 'Neutral']]) {
    await page.keyboard.press(key); await expect(page.locator('#current-action')).toHaveText(action);
  }
  await page.keyboard.press('3'); await page.keyboard.press('Space');
  await expect(page.locator('#play-state')).toHaveText('Stopped');
  await page.locator('[data-action="Neutral"]').click();
  await page.locator('#next').click(); await expect(page.locator('#current-action')).toHaveText('Happy');
  await page.locator('#previous').click(); await expect(page.locator('#current-action')).toHaveText('Neutral');
  await page.locator('[data-action="Walk"]').click();
  await expect.poll(() => page.evaluate(() => {
    const g = window.robotApp.animations.groups.get('Walk');
    return g.targetedAnimations.find(t => t.target.name === 'Root' && t.animation.targetProperty === 'position').target.position.z;
  }), { timeout: 4000 }).toBeGreaterThan(.05);
  expect(await page.evaluate(() => window.robotApp.animations.groups.get('Walk').isPlaying)).toBe(true);
  await page.locator('[data-action="Neutral"]').click();
  // Verify natural one-shot completion, without manually seeking the animation.
  await page.locator('[data-action="Happy"]').click();
  await expect(page.locator('#play-state')).toHaveText('Finished · neutral pose', { timeout: 5000 });
  await page.locator('[data-action="Neutral"]').click();
  await page.screenshot({ path: '../validation/desktop-preview.png', fullPage: true });
  metrics.browser = await page.evaluate(() => ({ userAgent: navigator.userAgent, secureContext: isSecureContext, hasWebXR: !!navigator.xr, xrStatus: window.robotApp.diagnostics.xrStatus }));
  metrics.desktopButtons = 'PASS'; metrics.keyboard = 'PASS'; metrics.javascriptErrors = errors;
  await fs.writeFile('../validation/animation-validation.json', JSON.stringify(metrics, null, 2));
  await fs.writeFile('../validation/browser-console.json', JSON.stringify(logs, null, 2));
  expect(errors).toEqual([]);
});

test('synthetic XR support initializes helper and requests AR only; rejected session recovers', async ({ page }) => {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.addInitScript(() => {
    const xr = new EventTarget();
    window.syntheticXRRequests = [];
    xr.isSessionSupported = async mode => mode === 'immersive-ar';
    xr.requestSession = async (mode, options) => { window.syntheticXRRequests.push({ mode, options }); throw new Error('Synthetic test: no physical headset'); };
    Object.defineProperty(navigator, 'xr', { configurable: true, value: xr });
  });
  await page.goto('/');
  await expect(page.locator('#xr-status')).toHaveText('AR supported', { timeout: 45000 });
  await expect(page.locator('#enter-ar')).toBeEnabled();
  await page.locator('#enter-ar').click();
  await expect(page.locator('#error')).toContainText('AR session could not start');
  const result = await page.evaluate(() => ({
    testKind: 'SYNTHETIC API MOCK - NOT PHYSICAL AR', hardwareTested: false,
    helperCreated: !!window.robotApp.diagnostics.xr,
    requests: window.syntheticXRRequests,
    clearAlpha: window.robotApp.diagnostics.scene.clearColor.a,
    floorRestored: window.robotApp.diagnostics.scene.getMeshByName('DesktopFloor').isEnabled(),
    mode: document.getElementById('mode').textContent,
  }));
  expect(result.requests).toHaveLength(1); expect(result.requests[0].mode).toBe('immersive-ar');
  expect(result.floorRestored).toBe(true); expect(result.mode).toBe('Desktop preview'); expect(result.clearAlpha).toBe(0);
  expect(errors).toEqual([]);
  await fs.writeFile('../validation/xr-synthetic-validation.json', JSON.stringify(result, null, 2));
});

test('missing GLB displays an actionable loading error', async ({ page }) => {
  await page.route('**/models/final_robot.glb', route => route.fulfill({ status: 404, body: 'Model unavailable for synthetic failure test' }));
  await page.goto('/');
  await expect(page.locator('#model-status')).toHaveText('Failed to load', { timeout: 15000 });
  await expect(page.locator('#error')).toContainText('public/models/final_robot.glb');
  await expect(page.locator('[data-action="Happy"]')).toBeDisabled();
});
