# Offline License Demo

This repo contains a **client-only** offline licensing flow. There is no server. It focuses on tamper detection and raising the cost of casual misuse, not on perfect anti-forgery. A determined attacker with local access can still bypass checks or generate their own licenses if they control the HMAC key. **Do not treat this as a strong security boundary.**

## Structure

- `keygen` generates a `license.lic` once per machine and writes a "run once" marker.
- `client_verifier` verifies the license against the current machine fingerprints.

## Run (offline)

```bash
python -m keygen.cli generate --out license.lic
python -m client_verifier.demo_app --license license.lic
```

## Packaging (PyInstaller)

Example command to build the keygen tool:

```bash
pyinstaller --onefile --name offline-keygen -m keygen.cli
```

## Security note

- This model is **offline**. It cannot enforce strong anti-forgery and cannot protect the HMAC key from extraction in a distributed binary. The model only provides basic tamper detection and raises the bar for trivial edits.
- The marker uses OS facilities when possible; if those are unavailable, it falls back to a local file marker, which is weaker.
