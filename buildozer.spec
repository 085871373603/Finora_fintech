[app]
# Finora - offline-first FinTech shell
title = Finora FinTech
package.name = finora
package.domain = id.finora
source.dir = .
source.include_exts = py,kv,png,jpg,atlas,json,md
version = 1.0.0
requirements = python3,kivy==2.3.2,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 36
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.ndk = 28c
android.private_storage = True
android.accept_sdk_license = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
