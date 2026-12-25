#!/bin/sh
# Build, test and sign the shortcuts. Signing contacts Apple through iCloud.
set -eu
cd "$(dirname "$0")"
python3 -m unittest discover -s tests
mkdir -p dist

build() {
    python3 src/build.py "$1" "build/$2.shortcut"
    plutil -lint "build/$2.shortcut"
    shortcuts sign --mode anyone --input "build/$2.shortcut" --output "dist/$2.shortcut"
    echo "Signed: dist/$2.shortcut"
}

build en WiFi-QR
build es WiFi-QR-ES
