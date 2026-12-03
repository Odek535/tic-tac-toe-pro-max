[app]

 title = Tic-Tac-Toe Pro Max
package.name = tictactoepro
package.domain = org.odekpro

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,wav,json

version = 4.0
requirements = python3==3.11.9,hostpython3==3.11.9,kivy==2.3.1

orientation = portrait
fullscreen = 0

android.permissions = INTERNET

android.api = 35
android.minapi = 24
android.archs = arm64-v8a

[buildozer]

log_level = 2
warn_on_root = 1
