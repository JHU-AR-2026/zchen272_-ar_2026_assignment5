# Q3 testing and submission status

Tested on Windows 11 using the existing `Q2d/final_robot.glb`. Q2a/Q2b/Q2c/Q2d and the Blender projects were not changed during Q3 implementation.

## 1. Desktop completion: PASS

- Vite development server starts at `http://127.0.0.1:5173`.
- Production build succeeds; production preview is tested at `http://127.0.0.1:4173`.
- The copied GLB is byte-identical to the Q2d source; its hash is in `validation/glb-structure.json`.
- Actual Babylon browser import creates exactly three groups: **Happy (6 targeted animations), Surprised (6), Walk (33)**. The six facial targets are two morph influences across the three material primitives. They do not indicate extra clips.
- One skeleton and three morph-target managers are loaded. Original robot materials remain assigned.
- Happy and Surprised independently reach approximately **0.982** influence near their sampled peak; the other expression remains zero. Tests measure actual imported morph targets.
- Walk changes left/right thigh, shin, foot and arm rotations. Its root translation is **[0, 0, 1.2000000477]** in glTF/Babylon coordinates, corresponding to 0.30 m at scale 0.25.
- Evaluated playback changes transforms; Walk advances during real-time playback. Leaving Walk and selecting Neutral restores the captured imported values exactly.
- A separate nonzero AR placement transform survives repeated action changes.
- HTML action/next/previous controls and all requested keyboard shortcuts pass browser interaction tests.
- Happy completes naturally once and restores neutral geometry. Walk uses loop playback. Stop halts playback; Neutral also restores pose.
- Missing-model requests produce an actionable visible error and leave animation buttons disabled.
- Successful-load tests report **zero uncaught JavaScript exceptions**.

Evidence:

- `validation/animation-validation.json`
- `validation/browser-test.log` and `validation/production-browser-test.log`
- `validation/browser-test-results.json`
- `validation/browser-console.json`
- `validation/desktop-preview.png` (actual browser screenshot)
- `validation/production-build.log`

The build emits a bundle-size warning for Babylon's rendering runtime. It does not prevent compilation or playback.

## 2. AR implementation: IMPLEMENTED; software checks PASS

- Real `WebXRDefaultExperience.CreateAsync` and `enterXRAsync('immersive-ar', ...)` calls are present.
- Runtime `isSecureContext`, `navigator.xr`, and `isSessionSupported('immersive-ar')` checks gate AR entry. Unsupported AR remains explicit Desktop preview; immersive-vr is never requested.
- The scene and canvas support alpha; clear alpha is 0. The desktop floor is disabled in AR, and there is no opaque skybox.
- The robot is placed in front of the XR camera using an unanimated world-placement parent. Optional local-floor alignment follows stable local tracking. No optional hit-test/overlay feature blocks startup.
- Controller-added, motion-controller initialization, component button-change and controller-removed observables are wired to the same animation controller used by desktop controls.
- Right A / right trigger advance; left X reverses; right B exits. Inputs fire only on released-to-pressed transitions; listeners are removed on disconnect.
- Real local Oculus Touch profiles are bundled; no controller-model download is necessary for input.
- Exit AR, session rejection and returning to desktop are handled.

**Synthetic tests are explicitly not physical tests:**

- `validation/xr-synthetic-validation.json`: an injected XR API mock allows actual Babylon helper initialization, records a request for **immersive-ar only**, rejects that request without a headset, and verifies recovery. No immersive session or passthrough was simulated as a success.
- `validation/controller-unit-tests.log`: simulated Babylon observables test button routing, held-button suppression, release/repress and disconnect cleanup. These tests do not involve physical controllers.

## 3. Physical demonstration: NOT TESTED / NOT RECORDED

The actual desktop browser exposes WebXR but reports **immersive-ar unsupported**. Its secure localhost context does not provide a working AR headset session. No physical Quest controller presses or passthrough frames were observed.

- Headset model / Horizon OS / Quest Browser version: **not available**.
- Immersive-ar on headset: **pending**.
- Physical A/X/trigger/B behavior: **pending**.
- Physical passthrough, floor placement and tracking: **pending**.
- `demo/q3_ar_demo.mp4`: **not created**; no placeholder or desktop-only proof was substituted.
- HTTPS tunnel / public deployment: **not started**.
- GitHub upload / course submission: **not performed**.

Follow `babylon_ar/README.md` for exact Windows and HTTPS/headset steps, then `demo/RECORDING.md` for the real recording sequence. Only after that test succeeds should this physical-test section be updated with the device, software versions, observed results and recording path.

## Reproduce

From `Q3/babylon_ar` on this machine:

```powershell
.\run.ps1 -Task validate:glb
.\run.ps1 -Task test:unit
.\run.ps1 -Task test
.\run.ps1 -Task build
$env:TEST_BASE_URL = 'http://127.0.0.1:4173'
.\run.ps1 -Task test
Remove-Item Env:TEST_BASE_URL
```

The wrapper selects an existing Node >=22.12 and invokes npm. Packages are pinned; the tested versions are listed in `babylon_ar/README.md` and `validation/installed-versions.json`. Fresh machines can run `run.ps1 -Task install` first. Google Chrome must be installed for the browser tests.

This Q3 work is ready for private-repository source review and physical headset validation. It is not a claim of complete assignment acceptance without the required genuine AR demonstration.
