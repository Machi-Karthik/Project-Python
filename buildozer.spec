[app]

# App name shown on the device and Play Store listing
title = Tic Tac Toe

# Package identity — MUST be unique on the Play Store and can never change
# after the first upload. Adjust the domain to one you control.
package.name = tictactoe
package.domain = com.machikarthik

source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_patterns = tests/*,*.spec,*.md,coin_toss.py

# Human-readable version (shown to users) — bump for every release
version = 1.0.0
# Internal integer version code — MUST strictly increase for every Play upload
android.numeric_version = 1

requirements = python3,kivy==2.3.0

icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/presplash.png
android.presplash_color = #0F172A

orientation = portrait
fullscreen = 0

# --- Android ---

# Google Play requires targeting a recent API level for new apps/updates
android.api = 35
android.minapi = 24
android.ndk_api = 24

# This game needs no permissions at all
android.permissions =

# Play Store requires 64-bit support; ship both common ABIs
android.archs = arm64-v8a, armeabi-v7a

# Produce an .aab for release (Play Store only accepts App Bundles);
# `buildozer android debug` still produces an .apk for local testing
android.release_artifact = aab

android.allow_backup = True
android.wakelock = False

[buildozer]

log_level = 2
warn_on_root = 1
