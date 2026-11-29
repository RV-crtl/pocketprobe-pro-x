#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
cat archive/RevE.zip.part* > PocketProbe-Pro-X_RevE.zip
echo '5ba753c458b8f2fadd8b42df4847b4698d9827a3a96d9899acadc0e6122e5da6  PocketProbe-Pro-X_RevE.zip' | sha256sum -c -
unzip -tq PocketProbe-Pro-X_RevE.zip
mkdir -p project
unzip -oq PocketProbe-Pro-X_RevE.zip -d project
