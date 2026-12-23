# Android testing (proposed manual procedure)

Use a dedicated emulator or authorized test device, a synthetic tenant and test credentials, never a production device or customer record. The Android app and API aren't included.

## Setup
- Start an emulator in Android Studio, connect a test build and confirm that test data is isolated.
- Check connectivity with `adb devices`; use Android Studio Logcat or `adb logcat` for minimal diagnostic context. Do not publish raw logs; they may contain secrets or personal data.
- Record build version, test fixture ID, device/emulator, expected result and sanitized observations.

## Exercises
1. Disable network using emulator controls; submit a synthetic event. Confirm the UI marks it pending and the UUID remains stable.
2. Restart the test device/app before reconnecting; verify the queued event is preserved.
3. Reconnect; reconcile source queue, API receipt and trusted record. Repeat acknowledgement-loss/retry in a controlled test API.
4. Set an emulator location or deny location permission. Verify the collection rule and understandable error handling.
5. Test timezone variations, missing mandatory inputs and blocked reason. Compare the API envelope with the contract.
6. Ask representative users to complete and block a task independently. Capture usability problems, data gaps and sign-off only once acceptance criteria are met.

Never interpret the commands or procedure as evidence of a completed device test. This repository has no APK, application logs or real backend.
