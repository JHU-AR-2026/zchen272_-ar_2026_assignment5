# zchen272_-ar_2026_assignment5

Assignment 5 for Johns Hopkins University Introduction to Augmented Reality (EN.601.654).

## Contents

- `Q2a/`: original robot OBJ, MTL and model image.
- `Q2b/`: colored robot OBJ, MTL and model image.
- `Q2c/`: facial-animation GLB, Happy/Surprised images, GIF demonstrations and validation reports.
- `Q2d/`: final GLB with Happy, Surprised and Walk clips, walking image/GIF and validation reports.
- `Q3/babylon_ar/`: Babylon.js, Vite and WebXR AR application, including the final GLB asset, desktop/XR controls and automated tests.
- `Q3/video/Q3.mp4`: supplied Q3 demonstration video.
- `HW5.blend` and `HW5.blend1`: original project and Blender backup.
- `HW5_Q2c_completed.blend`: facial animation project.
- `HW5_completed.blend`: final rigged project with three Actions.
- `HW5_Q2c_playback_preview.blend`: timeline-ready facial preview; Happy peaks at frame 10 and Surprised at frame 40.
- `HW5.pdf` and `HW5.docx`: assignment documents provided in the workspace.
- `scripts/`, `logs/` and `backups/`: Blender automation, validation evidence, render frames and saved source/IK backups.

## Run Q3

With Node.js 22.12+ and npm:

```powershell
cd Q3/babylon_ar
npm ci
npm run dev
```

Open `http://127.0.0.1:5173`. On the original Windows computer, `./run.ps1 -Task dev` selects an existing compatible Node runtime. See [Q3 setup and HTTPS instructions](Q3/babylon_ar/README.md) for headset testing, controller mappings and troubleshooting, and [Q3 testing notes](Q3/TESTING.md) for the recorded software validation scope.

Keyboard: `1` Happy, `2` Surprised, `3` Walk, `0` Neutral, `N` next, `P` previous, `Space` stop. XR controllers use right A/trigger for next, left X for previous and right B for exit. Physical AR requires a compatible headset and secure origin.

## Blender playback

Open `HW5_Q2c_playback_preview.blend` and press Play to view the facial expressions in sequence. In the original completed projects, facial Actions are retained separately and must be activated on the `FaceParts` Shape Key datablock to preview them individually. The final project's Walk Action is assigned to `RobotRig`.

Dependencies, build output, caches, local certificates and secrets are excluded from version control. The Blender, OBJ/MTL, GLB, image, document and supplied video deliverables are retained.
