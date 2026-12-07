[app]
title = LARBI Calculator
package.name = debiancalculator
package.domain = org.debiancalculator
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
android.minapi = 24
android.api = 35
android.archs = arm64-v8a, armeabi-v7a
p4a.branch = develop
android.accept_sdk_license = True
android.permissions =

[buildozer]
log_level = 2
warn_on_root = 1
