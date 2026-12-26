[app]
title = Black GTF
package.name = blackgtf
package.domain = org.gtf
source.dir = .
source.include_exts = py,json,png,jpg,kv,atlas
version = 1.0.0
requirements = python3,kivy==2.3.1,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0
android.permissions =
android.api = 35
android.minapi = 23
android.ndk = 25b
android.accept_sdk_license = True
android.archs = armeabi-v7a
android.allow_backup = True
android.private_storage = True
p4a.bootstrap = sdl2
# Pin python-for-android to a stable release compatible with the selected NDK.
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
