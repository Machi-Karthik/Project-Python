# Project-Python
Journey through learning Python.
During the first steps, it will be more AI and less me that is writing the code. But that will change as time progresses. I know that these days I don't need to learn the language to code, but I believe it will build my confidence as I get better at Python.

10.02.2025 : first file uploaded. It is a basic coin toss function and call.

---

# Tic Tac Toe — Android app (Kivy)

A Tic Tac Toe game written in Python with [Kivy](https://kivy.org), packaged
for the Google Play Store with [Buildozer](https://buildozer.readthedocs.io).

## Features

- **1 Player** vs AI with three difficulties — Easy, Medium, and an
  **Unbeatable** mode (minimax with alpha-beta pruning)
- **2 Players** on one device
- Score tracking across rounds, alternating first move each round
- No permissions, no ads, no internet — fully offline
- Works on desktop too (for development)

## Project layout

| File | Purpose |
|---|---|
| `main.py` | Kivy app: screens, board UI, input handling |
| `game_logic.py` | Pure game logic: win detection, minimax AI (no UI deps) |
| `buildozer.spec` | Android packaging config (API 35, arm64 + arm32, AAB release) |
| `assets/` | App icon (512×512) and launch splash |
| `tests/` | Unit tests for the game logic |
| `PRIVACY_POLICY.md` | Privacy policy required by the Play Store listing |

## Run on desktop

```bash
pip install kivy
python main.py
```

## Run the tests

```bash
python -m unittest discover tests
```

## Build for Android

Buildozer runs on **Linux** (on Windows, use WSL2). First-time builds
download the Android SDK/NDK and take a while.

```bash
pip install buildozer cython
sudo apt install -y git zip unzip openjdk-17-jdk autoconf libtool \
    pkg-config zlib1g-dev libncurses-dev libffi-dev libssl-dev

# Debug APK for testing on your own phone (enable USB debugging first):
buildozer android debug deploy run

# Signed release App Bundle (.aab) for the Play Store:
buildozer android release
```

The release artifact lands in `bin/`.

## Publish to the Play Store

1. **Create a signing key** (keep it safe — losing it means you can never
   update the app; never commit it):
   ```bash
   keytool -genkey -v -keystore release.keystore -alias tictactoe \
       -keyalg RSA -keysize 2048 -validity 10000
   ```
2. **Sign the build** by exporting these before `buildozer android release`:
   ```bash
   export P4A_RELEASE_KEYSTORE=$(pwd)/release.keystore
   export P4A_RELEASE_KEYSTORE_PASSWD=<your password>
   export P4A_RELEASE_KEYALIAS=tictactoe
   export P4A_RELEASE_KEYALIAS_PASSWD=<your password>
   ```
3. **Register** a [Google Play Console](https://play.google.com/console)
   developer account ($25 one-time fee).
4. **Create the app** in the Console, then complete the required
   declarations: content rating questionnaire, target audience, data
   safety form (declare **"no data collected"** — this app collects
   nothing), and link a **privacy policy URL** (host `PRIVACY_POLICY.md`
   anywhere public, e.g. GitHub Pages).
5. **Upload** the `.aab` from `bin/` to an internal-testing track first,
   verify it on a real device, then promote to production.
6. For each update: bump `version` and `android.numeric_version` in
   `buildozer.spec`, rebuild, upload.

> Note: `package.domain` in `buildozer.spec` is `com.machikarthik` — the
> resulting application ID (`com.machikarthik.tictactoe`) must be unique on
> the Play Store and can never change after your first upload.
