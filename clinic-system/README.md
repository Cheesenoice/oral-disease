# Clinic system

The app, clinic service and clinic portal are grouped here because they form one demonstration subsystem. Their code remains in separate components with distinct build and runtime roles.

| Component | Responsibility | Entry point |
|---|---|---|
| `android-app/` | Android patient app, local ONNX inference, image history | [Build guide](android-app/README.md) |
| `clinic-api/` | Local-network API, SQLite demo records and uploaded consented cases | [API and demo guide](clinic-api/README.md) |
| `clinic-portal/` | Dentist and reception web UI served by the API | `clinic-portal/src/` |

`web-demo/` remains at the repository root. Android packages it into the APK, so it is a shared frontend source rather than a fourth clinic-system component.

From the repository root, install portal dependencies and build it with:

```powershell
Push-Location clinic-system/clinic-portal
npm ci
npm run build
Pop-Location
```

Then launch the local clinic demo with `./clinic-demo.ps1`. Rebuild the Android patient APK with `./clinic-system/android-app/build-local.ps1` after restoring `web-demo` dependencies with `npm ci` in `web-demo/`.
