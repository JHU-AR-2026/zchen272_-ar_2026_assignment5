# Required physical Q3 recording

Status: **not recorded**. This environment did not provide a working physical immersive-ar headset session. Do not rename a render or a keyboard-only desktop video to `q3_ar_demo.mp4`.

## Capture sequence

1. Follow the HTTPS/headset procedure in `../babylon_ar/README.md`. Verify the page loads the real robot and detects all three clips.
2. Use the Quest system camera/recording interface to start video recording. Exact menu labels vary with Horizon OS; open the system menu and select its camera/record-video control. Include microphone narration if you want to identify button presses.
3. Show the app in the headset browser, then select **Enter AR**.
4. Show the actual room through passthrough with the robot in front of you. Keep enough clear space to observe the 30 cm translated walk path.
5. Say "right A: Happy" and press physical A once. Keep the face in view for the complete one-shot expression (about 0.8 s).
6. Say "right A: Surprised" and press A once. Wait for the complete expression.
7. Say "right A: Walk" and press A once. Record at least two encoded step cycles (about 2 s), showing arms, knees, feet and forward movement. A fixed object in the room helps demonstrate travel.
8. Press A again for Neutral and show that the robot returns to its original placement. Press left X to show reverse cycling if desired.
9. Press right B to exit AR, then stop recording using the headset system interface.
10. Review the actual video: some devices/OS versions restrict passthrough recording. If the room is black in the capture, the video does not demonstrate passthrough. Use a permitted headset capture method or an external camera recording the headset's real AR output; document the method honestly. Do not composite a fake room background.
11. Transfer the genuine MP4 using the headset's file-transfer/export feature and save it at `Q3/demo/q3_ar_demo.mp4`.
12. Check that it decodes, includes all three physical button-triggered actions and actual AR, and has no private room details you do not want to submit. Update `Q3/TESTING.md` with headset model, browser/OS versions, date, controller results and capture method.

The code's simulated observable tests and mocked XR initialization are separate software tests. They cannot replace this recording or be marked as physical controller verification.
