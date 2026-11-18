import './style.css';
import { createRobotScene } from './scene.js';
const $ = id => document.getElementById(id);
const ui = {
  model: text => { $('model-status').textContent = text; },
  groups: count => { $('group-count').textContent = `${count} / 3`; },
  controllers: text => { $('controller-status').textContent = text; },
  animation: ({ action, playing, reason }) => {
    $('current-action').textContent = action; $('viewer-action').textContent = action;
    $('play-state').textContent = playing ? (action === 'Walk' ? 'Looping' : 'Playing once') : reason === 'finished' ? 'Finished · neutral pose' : reason === 'stopped' ? 'Stopped' : 'Ready';
    document.querySelectorAll('[data-action]').forEach(b => { b.classList.toggle('selected', b.dataset.action === action); b.setAttribute('aria-pressed', String(b.dataset.action === action)); });
  },
  xr: (status, supported, message) => { $('xr-status').textContent = status; $('ar-message').textContent = message; $('enter-ar').disabled = !supported; },
  mode: ar => { document.body.classList.toggle('xr-active', ar); $('mode').textContent = ar ? 'Immersive AR' : 'Desktop preview'; $('exit-ar').hidden = !ar; },
  error: message => { $('error').textContent = message; $('error').hidden = false; },
};
try {
  const app = await createRobotScene($('renderCanvas'), ui);
  window.robotApp = app;
  for (const button of document.querySelectorAll('[data-action]')) { button.disabled = false; button.addEventListener('click', () => app.animations.play(button.dataset.action)); }
  for (const [id, action] of [['next', 'nextAction'], ['previous', 'previousAction'], ['stop', 'stopAllActions']]) { $(id).disabled = false; $(id).addEventListener('click', () => app.animations[action]()); }
  $('enter-ar').addEventListener('click', () => app.enterAR());
  $('exit-ar').addEventListener('click', () => app.exitAR());
  const keys = { '1': 'playHappy', '2': 'playSurprised', '3': 'playWalk', '0': 'resetToNeutral', n: 'nextAction', p: 'previousAction', ' ': 'stopAllActions' };
  window.addEventListener('keydown', event => {
    if (event.repeat || event.ctrlKey || event.altKey || event.metaKey || /INPUT|TEXTAREA|SELECT/.test(event.target.tagName)) return;
    const action = keys[event.key.toLowerCase()];
    if (action) { event.preventDefault(); app.animations[action](); }
  });
  console.info('[Q3] ready', app.diagnostics.inspect());
} catch (error) {
  console.error('[Q3] startup failed', error);
  ui.model('Failed to load');
  ui.error(`Robot setup failed: ${error.message}. Confirm public/models/final_robot.glb exists, run the Vite server, and reload.`);
}
