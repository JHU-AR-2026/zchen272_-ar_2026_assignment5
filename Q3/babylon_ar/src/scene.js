import { Engine } from '@babylonjs/core/Engines/engine.js';
import { Scene } from '@babylonjs/core/scene.js';
import { ArcRotateCamera } from '@babylonjs/core/Cameras/arcRotateCamera.js';
import { Vector3, Quaternion } from '@babylonjs/core/Maths/math.vector.js';
import { Color3, Color4 } from '@babylonjs/core/Maths/math.color.js';
import { HemisphericLight } from '@babylonjs/core/Lights/hemisphericLight.js';
import { DirectionalLight } from '@babylonjs/core/Lights/directionalLight.js';
import { TransformNode } from '@babylonjs/core/Meshes/transformNode.js';
import { MeshBuilder } from '@babylonjs/core/Meshes/meshBuilder.js';
import { StandardMaterial } from '@babylonjs/core/Materials/standardMaterial.js';
import { ImportMeshAsync } from '@babylonjs/core/Loading/sceneLoader.js';
import { WebXRDefaultExperience } from '@babylonjs/core/XR/webXRDefaultExperience.js';
import { WebXRState } from '@babylonjs/core/XR/webXRTypes.js';
import { WebXRMotionControllerManager } from '@babylonjs/core/XR/motionController/webXRMotionControllerManager.js';
import '@babylonjs/core/XR/motionController/webXROculusTouchMotionController.js';
import '@babylonjs/core/XR/motionController/webXRGenericMotionController.js';
import '@babylonjs/loaders/glTF/index.js';
import '@babylonjs/core/Rendering/edgesRenderer.js';
import { AnimationController } from './animationController.js';
import { bindXRControllers } from './xrController.js';

export async function createRobotScene(canvas, ui) {
  const engine = new Engine(canvas, true, { alpha: true, preserveDrawingBuffer: true, stencil: true });
  const scene = new Scene(engine);
  scene.useRightHandedSystem = true;
  scene.clearColor = new Color4(0, 0, 0, 0);
  const camera = new ArcRotateCamera('DesktopCamera', Math.PI / 2, 1.28, 1.75, new Vector3(0, .43, 0), scene);
  camera.minZ = .01; camera.lowerRadiusLimit = .8; camera.upperRadiusLimit = 4; camera.wheelPrecision = 80;
  camera.attachControl(canvas, true);
  const hemi = new HemisphericLight('Soft daylight', new Vector3(0, 1, 0), scene); hemi.intensity = 1.4;
  const key = new DirectionalLight('Key light', new Vector3(-.4, -1, -.6), scene); key.intensity = 2;
  const placement = new TransformNode('ARPlacement', scene);
  const modelScale = .25; // Original 3.2-unit robot becomes approximately 80 cm tall.
  const modelRoot = new TransformNode('ModelScale', scene); modelRoot.parent = placement; modelRoot.scaling.setAll(modelScale);
  const floor = MeshBuilder.CreateGround('DesktopFloor', { width: 2.5, height: 2.5 }, scene);
  floor.position.y = -.005;
  const mat = new StandardMaterial('DesktopFloorMaterial', scene); mat.diffuseColor = new Color3(.14, .19, .26); mat.specularColor = Color3.Black(); mat.alpha = .38; floor.material = mat;
  // The glTF loader must not auto-start Walk before neutral transforms are captured.
  const result = await ImportMeshAsync('/models/final_robot.glb', scene, { pluginOptions: { gltf: { animationStartMode: 0 } } });
  const importedNodes = [...result.meshes, ...result.transformNodes];
  for (const node of new Set(importedNodes)) if (!node.parent) node.parent = modelRoot;
  const groups = result.animationGroups;
  console.table(scene.animationGroups.map(g => ({ name: g.name, targets: g.targetedAnimations.length, from: g.from, to: g.to })));
  ui.model('Loaded · original materials'); ui.groups(groups.length);
  const animations = new AnimationController(groups, ui.animation);
  engine.runRenderLoop(() => scene.render());
  const resize = () => engine.resize(); window.addEventListener('resize', resize);
  let xr = null;
  let disposeInput = () => {};
  let arSupported = false;
  let xrStatus = 'Not checked';
  let savedPlacement;
  let hasFloorSpace = false;
  const exitAR = async () => {
    try { if (xr?.baseExperience.state === WebXRState.IN_XR) await xr.baseExperience.exitXRAsync(); }
    catch (e) { ui.error(`Could not exit AR: ${e.message}. Use the headset system menu.`); }
  };
  function placeInFront(xrCamera) {
    const forward = xrCamera.getForwardRay().direction.clone(); forward.y = 0;
    if (forward.lengthSquared() < .001) forward.set(0, 0, -1);
    forward.normalize();
    placement.position.copyFrom(xrCamera.position.add(forward.scale(1.35)));
    // A tracked local reference space remains world-stable without floor detection.
    placement.position.y = hasFloorSpace ? 0 : xrCamera.position.y - 1.5;
    const towardUser = forward.negate();
    placement.rotationQuaternion = Quaternion.RotationAxis(Vector3.Up(), Math.atan2(towardUser.x, towardUser.z));
  }
  async function initializeXR() {
    if (!window.isSecureContext) { xrStatus = 'Requires HTTPS'; ui.xr(xrStatus, false, 'Use a trusted HTTPS origin on the headset. Desktop preview remains available.'); return; }
    if (!navigator.xr) { xrStatus = 'WebXR unavailable'; ui.xr(xrStatus, false, 'This browser has no WebXR API. Use the explicit desktop preview or a compatible headset browser.'); return; }
    try {
      arSupported = await navigator.xr.isSessionSupported('immersive-ar');
      if (!arSupported) { xrStatus = 'AR unsupported'; ui.xr(xrStatus, false, 'immersive-ar is unavailable here. Desktop preview is active. No VR substitute is used.'); return; }
      WebXRMotionControllerManager.UseOnlineRepository = false;
      for (const profile of ['oculus-touch-v3', 'meta-quest-touch-plus', 'meta-quest-touch-pro']) WebXRMotionControllerManager.RegisterFallbacksForProfileId(profile, ['oculus-touch']);
      xr = await WebXRDefaultExperience.CreateAsync(scene, {
        disableDefaultUI: true, disableTeleportation: true, disablePointerSelection: true, ignoreNativeCameraTransformation: true,
        inputOptions: { doNotLoadControllerMeshes: true },
        uiOptions: { sessionMode: 'immersive-ar', referenceSpaceType: 'local' },
      });
      disposeInput = bindXRControllers(xr.input, animations, { onStatus: ui.controllers, onExit: exitAR });
      xr.baseExperience.onInitialXRPoseSetObservable.add(placeInFront);
      xr.baseExperience.onStateChangedObservable.add(state => {
        if (state === WebXRState.IN_XR) ui.mode(true);
        if (state === WebXRState.NOT_IN_XR) {
          animations.resetToNeutral();
          floor.setEnabled(true);
          if (savedPlacement) { placement.position.copyFrom(savedPlacement.position); placement.rotationQuaternion = savedPlacement.rotation; }
          scene.activeCamera = camera; camera.attachControl(canvas, true); ui.mode(false);
        }
      });
      xrStatus = 'AR supported'; ui.xr(xrStatus, true, 'Ready. Open in the headset browser, then enter passthrough AR.');
    } catch (e) { xrStatus = 'AR initialization failed'; ui.xr(xrStatus, false, e.message); console.error('[XR]', e); }
  }
  async function enterAR() {
    if (!xr || !arSupported) return;
    savedPlacement = { position: placement.position.clone(), rotation: placement.rotationQuaternion?.clone() || null };
    animations.resetToNeutral(); floor.setEnabled(false);
    try {
      // Start with stable local tracking. Floor support is optional and never blocks entry.
      hasFloorSpace = false;
      await xr.baseExperience.enterXRAsync('immersive-ar', 'local', xr.renderTarget, { optionalFeatures: ['local-floor'] });
      try {
        const manager = xr.baseExperience.sessionManager;
        const floorSpace = await manager.session.requestReferenceSpace('local-floor');
        manager.baseReferenceSpace = floorSpace;
        manager.referenceSpace = floorSpace;
        hasFloorSpace = true;
        scene.onBeforeRenderObservable.addOnce(() => placeInFront(xr.baseExperience.camera));
        console.info('[XR] local-floor placement enabled');
      } catch {
        console.info('[XR] local-floor unavailable; stable local placement uses estimated 1.5 m eye height');
      }
    } catch (e) {
      floor.setEnabled(true); ui.mode(false); ui.error(`AR session could not start: ${e.message}. Check headset support and HTTPS trust.`); console.error('[XR] entry failed', e);
    }
  }
  // Exposed diagnostics reference the actual scene and imported groups, enabling measured browser tests.
  const diagnostics = {
    scene, engine, animations, groups, placement, modelRoot, result,
    get xr() { return xr; }, get xrStatus() { return xrStatus; }, get arSupported() { return arSupported; },
    inspect: () => ({ groups: groups.map(g => ({ name: g.name, targets: g.targetedAnimations.length })), skeletons: result.skeletons.length, morphManagers: scene.morphTargetManagers.length, materials: result.meshes.filter(m => m.material).map(m => ({ mesh: m.name, material: m.material.name })), secureContext: window.isSecureContext, xrStatus, hardwareTested: false }),
  };
  await initializeXR();
  return { animations, enterAR, exitAR, diagnostics, dispose() { disposeInput(); animations.dispose(); xr?.dispose(); window.removeEventListener('resize', resize); scene.dispose(); engine.dispose(); } };
}
