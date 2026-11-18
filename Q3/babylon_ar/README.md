# Assignment 5 - Q3 AR Robot Animation

Babylon.js WebXR application for EN.601.654. It loads the existing Q2.d robot, preserves its materials, hierarchy, skeleton and morph targets, and routes desktop and XR controls through the same `AnimationController`.

**Status:** desktop animation tests pass. Real immersive-ar initialization and controller handlers are implemented. Physical headset/passthrough/controller testing and the required AR recording remain pending. See [../TESTING.md](../TESTING.md).

## Requirements and installed versions

- Windows 11; a modern WebGL browser. Automated browser tests use installed Google Chrome.
- Node.js **22.12 or newer** and npm. Tested with Node **24.22.1**, npm **9.7.2**.
- `@babylonjs/core` **9.36.0**, `@babylonjs/loaders` **9.36.0**.
- Vite **8.3.8**, `@playwright/test` **1.65.1**.
- For AR: a compatible headset/browser supporting `immersive-ar`, tracked controllers and a trusted secure origin. Quest passthrough support is checked at runtime, never inferred from its name.

Dependencies were resolved from the npm stable tags and pinned in `package.json` / `package-lock.json`. No CDN script dependency is required for the app or Quest controller profiles.

## Start on this computer

PowerShell:

```powershell
Set-Location -LiteralPath 'F:\陈子璇\JHU\JHU上课\26fall\EN601.654(ar)\Assignment5\Q3\babylon_ar'
.\run.ps1 -Task dev
```

Open **http://127.0.0.1:5173/**. The server uses a fixed port and reports an error if it is occupied. Stop it with Ctrl+C in its terminal.

The system's default Node is v18.14.2, which is too old for this Vite version. `run.ps1` selects an existing Node >=22.12, including the available Codex Node v24, and invokes npm with it. It changes PATH only in that PowerShell process. It does not install or alter the system Node. You can explicitly select another runtime:

```powershell
$env:NODE_EXE = 'C:\path\to\compatible\node.exe'
.\run.ps1 -Task dev
```

## Installation and normal npm commands

On a machine where `node --version` is already >=22.12:

```powershell
npm ci
npm run dev
npm run validate:glb
npm run test:unit
npm test
npm run build
npm run preview
```

On this machine use `run.ps1 -Task install`, `validate:glb`, `test:unit`, `test`, `build` or `preview` instead. `install` invokes `npm ci` using the lockfile. Browser tests require installed Google Chrome; they do not download a browser. Production preview serves **http://127.0.0.1:4173/**. `dist/` is regenerable and excluded from Git.

## Controls

| Input | Action |
| --- | --- |
| Right Quest A | Next: Neutral -> Happy -> Surprised -> Walk -> Neutral |
| Left Quest X | Previous action in that order |
| Right trigger | Next action fallback |
| Right Quest B | Exit AR |
| Headset system menu | System-level exit / browser return |
| 1 / 2 / 3 / 0 | Happy / Surprised / Walk / Neutral |
| N / P | Next / Previous |
| Space | Stop the current playback |
| HTML buttons | Same actions, plus Enter AR and Exit AR |
| Desktop drag / wheel | Orbit / zoom |

Only released-to-pressed transitions route an action. Holding a button does not keep cycling. Component IDs and handedness are inspected after motion-controller initialization. Disconnecting removes component and initialization listeners. Local Oculus Touch profiles and Quest profile fallbacks are registered; a generic right trigger works where a face button is unavailable. Hand-only input is not a replacement for the assignment's controller demonstration.

## Animation behavior

- **Neutral:** original imported rest transforms and zero facial morph influences. Not a fourth GLB clip.
- **Happy:** imported morph animation, once, then returns to neutral geometry. The selected state stays Happy until the next control input.
- **Surprised:** imported morph animation, once, then returns to neutral geometry.
- **Walk:** imported skeletal animation, looping. Original root translation is retained: 1.2 model units / 0.30 m at the AR model scale. Each loop repeats the encoded path from its start; it does not accumulate unlimited displacement.
- Every switch stops all groups, restores captured imported animation properties, then starts the selected group. No expressions are synthesized using mesh transforms.
- `ARPlacement` is a separate, unanimated parent. Restoring animation targets does not reset this placement.

The loader uses the current module-level `ImportMeshAsync` API with `animationStartMode: 0`, preventing the first imported clip from starting before the neutral state is captured. All three groups are selected by exact name. The browser console prints names, target counts and playback events.

## Genuine AR configuration

`WebXRDefaultExperience.CreateAsync` initializes real Babylon WebXR input and an XR camera. Entry explicitly requests **immersive-ar**, never immersive-vr. Runtime support and secure-context checks gate Enter AR. Canvas alpha is enabled, the scene clears transparently, and the desktop floor is disabled in AR. No skybox blocks passthrough. Right B calls `exitXRAsync`; the browser button and the headset system menu are additional exit mechanisms. HTML controls may not be visible inside the headset unless its browser supports overlays; controllers work without DOM overlay support.

On entry, the approximately **80 cm tall** robot is placed **1.35 m** ahead of the XR camera, facing the user. Placement initially uses world-stable `local` tracking. If an optional `local-floor` reference space is available, it is used for floor alignment. Otherwise an estimated standing eye height of 1.5 m sets the base height. This fallback is approximate, not a detected physical surface. No hit-test, persistent XRAnchor or plane detection is required for startup. Exiting restores the desktop placement and neutral pose.

## HTTPS for headset testing

`http://127.0.0.1` is suitable for the Windows desktop preview. An ordinary `http://<PC-LAN-IP>:5173` on the headset is **not** a secure-origin AR solution.

### Practical option: an explicitly user-started temporary HTTPS tunnel

**No tunnel or deployment was started during implementation.** Starting the following tunnel exposes the built app and robot asset to anyone who can access its URL. Run it only if you authorize that temporary exposure. Stop the tunnel after testing. It serves the production build, not the Vite source server.

1. Obtain `cloudflared` from the [official Cloudflare downloads](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/) if you choose this option. It is not installed by this project.
2. In project terminal A:

   ```powershell
   .\run.ps1 -Task build
   .\run.ps1 -Task preview
   ```

3. In terminal B, deliberately start the tunnel:

   ```powershell
   cloudflared tunnel --url http://127.0.0.1:4173
   ```

4. Copy the exact `https://<random>.trycloudflare.com` URL printed by Cloudflare. In terminal A, stop preview with Ctrl+C, allow **only that hostname**, and restart:

   ```powershell
   $env:Q3_ALLOWED_HOST = '<random>.trycloudflare.com'
   .\run.ps1 -Task preview
   ```

   Keep terminal B running. Do not include `https://` or a path in `Q3_ALLOWED_HOST`. The project never sets Vite's allowedHosts to `true`.

5. Open that exact HTTPS URL in **Meta Quest Browser on the headset**, not in a PC browser mirrored over a link. Cloudflare provides the browser-trusted HTTPS endpoint. Wait for the model and `AR supported` status.
6. Click **Enter AR** and handle any browser XR permission prompt yourself. If unsupported, the page stays in explicit Desktop preview and explains the issue.
7. Confirm the actual room is visible behind the robot. With controllers awake, press **right A once**, wait for Happy, press A for Surprised, then A for Walk. Observe the skeleton and 30 cm forward travel. Press A again for Neutral. Use left X to reverse the sequence.
8. Press **right B** to exit; use the headset system menu if needed. Stop Cloudflare with Ctrl+C after testing.

See [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) and [Vite host allowlists](https://vite.dev/config/server-options.html#server-allowedhosts). Tunnels depend on external connectivity and are not a physical AR test until run on the headset.

### Local HTTPS alternative

Use an existing private key and certificate trusted by **both** Windows and the headset browser. Store PEMs in ignored `.certs/dev-key.pem` and `.certs/dev-cert.pem`, or set `HTTPS_KEY` / `HTTPS_CERT` to their paths. The certificate must cover the PC hostname/IP opened by the headset.

```powershell
.\run.ps1 -Task dev:https
```

The app then serves port 5173 over HTTPS on LAN interfaces. Certificate creation/trust installation and any firewall change are user-managed; the project does not change those settings. A locally generated development certificate trusted only on Windows does not establish trust on Quest. Do not bypass certificate warnings and assume that proves secure WebXR access. If headset certificate trust is unavailable, use the deliberate HTTPS tunnel procedure instead.

## Validation and recording

`npm run validate:glb` verifies byte identity with `../../Q2d/final_robot.glb`, GLB headers, three exact clips, morph channels, skeleton channels and materials. Browser tests load the actual GLB into WebGL, measure morph weights and changed skeletal transforms, test controls and restoration, test error handling, and separately mock XR support to test initialization/rejection handling. Controller tests simulate Babylon observables to check A/X/trigger/B routing and disconnect cleanup. **Mocks do not establish physical XR success.**

Results and screenshots are in `../validation/`. Tests can also be run against a production preview:

```powershell
$env:TEST_BASE_URL = 'http://127.0.0.1:4173'
.\run.ps1 -Task test
Remove-Item Env:TEST_BASE_URL
```

Start `run.ps1 -Task preview` in another terminal before the production test to reuse that running server. Likewise, keeping the development server running allows the default tests to reuse it.

No `../demo/q3_ar_demo.mp4` was fabricated. Follow [../demo/RECORDING.md](../demo/RECORDING.md) on a headset to produce that required file.

## Troubleshooting

- **Node version error:** use `run.ps1` or select Node >=22.12. No global npm upgrade is needed.
- **Model error:** verify `public/models/final_robot.glb`, start Vite from this directory, and use HTTP(S), not `file://`. Error text stays visible and action buttons remain disabled.
- **AR unsupported / unavailable:** use the headset's own compatible browser and check its current immersive-ar support. PC Chrome without compatible XR hardware is expected to report unsupported.
- **No A/X response:** wake physical controllers and inspect connected handedness/components in remote browser logs. The right trigger provides a fallback. The page logs initialization, presses and selected actions.
- **Host blocked through a tunnel:** set `Q3_ALLOWED_HOST` to the exact generated hostname in the preview terminal and restart preview.
- **Floor offset in fallback mode:** local-floor was unavailable; the 1.5 m eye-height estimate may differ from the user's pose. Prefer a correctly calibrated local-floor session. Physical placement still needs headset verification.
- **Walking seems to reset:** looping repeats the finite translated clip. Switching away intentionally restores the start/rest transforms; AR placement remains stable.
- **Build chunk warning:** Babylon's rendering runtime creates a roughly 1.8 MB main chunk before compression. This is a size warning, not a failed build.
- **No video:** physical headset recording is a remaining manual requirement; see the recording guide.

## Files and submission

Commit `src/`, `tests/`, `scripts/`, HTML, config, `run.ps1`, package files, this README and **public/models/final_robot.glb**. The model asset is intentionally retained. Exclude `node_modules`, `dist`, `.npm-cache`, local certs, secrets and caches via `.gitignore`. Q2 source files are never edited by the app or tests. Nothing was uploaded to GitHub or submitted.

API references: [Babylon AR](https://doc.babylonjs.com/features/featuresDeepDive/webXR/webXRARFeatures), [Babylon controller input](https://doc.babylonjs.com/features/featuresDeepDive/webXR/webXRInputControllerSupport), [Vite requirements](https://vite.dev/guide/), [Meta WebXR feature detection](https://developers.meta.com/vr/documentation/web/webxr-overview/).
