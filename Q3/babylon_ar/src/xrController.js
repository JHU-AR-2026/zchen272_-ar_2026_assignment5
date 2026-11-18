/** Button routing is separate from XR startup so rising edges and cleanup can be tested. */
export function bindXRControllers(input, animations, { onStatus = () => {}, onExit = () => {} } = {}) {
  const connected = new Map();
  const report = () => onStatus([...connected.values()].map(v => v.hand).join(', ') || 'None connected');
  function remove(controller) {
    const binding = connected.get(controller.uniqueId);
    if (!binding) return;
    for (const [observable, observer] of binding.observers) observable.remove(observer);
    for (const [observable, observer] of binding.components || []) observable.remove(observer);
    connected.delete(controller.uniqueId);
    console.info('[XR] controller disconnected', controller.uniqueId);
    report();
  }
  function add(controller) {
    remove(controller);
    const hand = controller.inputSource.handedness || 'none';
    const binding = { hand, observers: [] };
    connected.set(controller.uniqueId, binding);
    console.info('[XR] controller connected', controller.uniqueId, 'handedness:', hand);
    report();
    const watch = (observable, handler) => binding.observers.push([observable, observable.add(handler)]);
    function initialize(motion) {
      // Some runtimes initialize a replacement profile; don't retain old button listeners.
      for (const [observable, observer] of binding.components || []) observable.remove(observer);
      binding.components = [];
      const ids = motion.getComponentIds();
      console.info('[XR] available components', hand, ids);
      const entries = ids.map(id => [id, motion.getComponent(id)]).filter(([, c]) => c);
      const byId = (regex) => entries.find(([id]) => regex.test(id));
      const faceButton = byId(hand === 'right' ? /(^|[-_])a([-_]|$)/i : /(^|[-_])x([-_]|$)/i)
        || entries.find(([id, c]) => c.type === 'button' && !/menu|system|[by]-button/i.test(id));
      const trigger = entries.find(([, c]) => c.type === 'trigger') || byId(/trigger/i);
      const exit = hand === 'right' ? byId(/(^|[-_])b([-_]|$)/i) : null;
      const routes = [];
      if (faceButton && ['left', 'right'].includes(hand)) routes.push([faceButton, hand === 'right' ? () => animations.nextAction() : () => animations.previousAction(), hand === 'right' ? 'Next action' : 'Previous action']);
      if (hand === 'right' && trigger && trigger[1] !== faceButton?.[1]) routes.push([trigger, () => animations.nextAction(), 'Next action (trigger)']);
      if (exit) routes.push([exit, onExit, 'Exit AR']);
      for (const [[id, component], callback, label] of routes) {
        let held = !!component.pressed;
        const observer = component.onButtonStateChangedObservable.add((change) => {
          const pressed = change.changes?.pressed?.current ?? change.pressed;
          if (typeof pressed !== 'boolean') return;
          if (pressed && !held) {
            console.info('[XR] button pressed', hand, id, label);
            try { callback(); } catch (error) { console.error('[XR] action failed', error); }
          }
          held = pressed;
        });
        binding.components.push([component.onButtonStateChangedObservable, observer]);
      }
      if (!routes.length) console.warn('[XR] no mapped buttons; inspect the logged profile components', hand);
    }
    watch(controller.onMotionControllerInitObservable, initialize);
    if (controller.motionController) initialize(controller.motionController);
  }
  const added = input.onControllerAddedObservable.add(add);
  const removed = input.onControllerRemovedObservable.add(remove);
  for (const controller of input.controllers || []) add(controller);
  return () => {
    input.onControllerAddedObservable.remove(added);
    input.onControllerRemovedObservable.remove(removed);
    for (const id of [...connected.keys()]) remove({ uniqueId: id });
  };
}
