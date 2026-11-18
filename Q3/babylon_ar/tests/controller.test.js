import test from 'node:test';
import assert from 'node:assert/strict';
import { Observable } from '@babylonjs/core/Misc/observable.js';
import { bindXRControllers } from '../src/xrController.js';

test('simulated XR observables route A/X/trigger/B once per press and remove listeners', async () => {
  const input = { onControllerAddedObservable: new Observable(), onControllerRemovedObservable: new Observable(), controllers: [] };
  const calls = { next: 0, previous: 0, exit: 0 };
  const dispose = bindXRControllers(input, { nextAction: () => calls.next++, previousAction: () => calls.previous++ }, { onExit: () => calls.exit++ });
  const make = hand => {
    const components = Object.fromEntries((hand === 'right' ? ['a-button', 'b-button', 'xr-standard-trigger'] : ['x-button']).map(id => [id, { type: id.includes('trigger') ? 'trigger' : 'button', pressed: false, onButtonStateChangedObservable: new Observable() }]));
    const controller = { uniqueId: hand, inputSource: { handedness: hand }, onMotionControllerInitObservable: new Observable() };
    input.onControllerAddedObservable.notifyObservers(controller);
    controller.onMotionControllerInitObservable.notifyObservers({ getComponentIds: () => Object.keys(components), getComponent: id => components[id] });
    return { controller, components };
  };
  const right = make('right'), left = make('left');
  const press = (c, pressed) => { c.pressed = pressed; c.changes = { pressed: { current: pressed } }; c.onButtonStateChangedObservable.notifyObservers(c); };
  press(right.components['a-button'], true); press(right.components['a-button'], true);
  assert.equal(calls.next, 1);
  press(right.components['a-button'], false); press(right.components['a-button'], true);
  press(right.components['xr-standard-trigger'], true); assert.equal(calls.next, 3);
  press(left.components['x-button'], true); assert.equal(calls.previous, 1);
  press(right.components['b-button'], true); assert.equal(calls.exit, 1);
  input.onControllerRemovedObservable.notifyObservers(right.controller);
  await new Promise(resolve => setTimeout(resolve, 10));
  assert.equal(right.components['a-button'].onButtonStateChangedObservable.observers.length, 0);
  press(right.components['a-button'], false); press(right.components['a-button'], true); assert.equal(calls.next, 3);
  dispose();
  await new Promise(resolve => setTimeout(resolve, 10));
  assert.equal(left.components['x-button'].onButtonStateChangedObservable.observers.length, 0);
  assert.equal(input.onControllerAddedObservable.observers.length, 0);
});
