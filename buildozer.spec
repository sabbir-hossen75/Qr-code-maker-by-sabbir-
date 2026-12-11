[app]
title = QR Code Maker
package.name = qrcodemaker
package.domain = org.sabbir
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf
version = 1.1

requirements = python3,kivy==2.3.0,qrcode,pillow,pyjnius,android

orientation = portrait
fullscreen = 0

icon.filename = %(source.dir)s/icon.png
icon.adaptive_foreground.filename = %(source.dir)s/icon_fg.png
icon.adaptive_background.filename = %(source.dir)s/icon_bg.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #F1F5F9

android.permissions = WRITE_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
