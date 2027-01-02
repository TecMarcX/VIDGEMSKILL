#!/usr/bin/env bash
set -Eeuo pipefail

qa_dir=$(mktemp -d)
export ANDROID_AVD_HOME="$qa_dir/avd"
mkdir -p "$ANDROID_AVD_HOME"
export ANDROID_SERIAL=emulator-5554
build_tools=$(find "$ANDROID_HOME/build-tools" -mindepth 1 -maxdepth 1 -type d | sort -V | tail -1)
export PATH="$build_tools:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
phase="firma y metadatos"
diagnostico() {
  local rc=$1 line=$2
  printf '::error::Android falló durante %s (línea %s, código %s).\n' "$phase" "$line" "$rc"
  if [[ -f "$qa_dir/emulator.log" ]]; then
    tail -18 "$qa_dir/emulator.log" | cut -c1-250 | while IFS= read -r row; do printf '::notice::%s\n' "${row//%/%25}"; done
  fi
}
trap 'diagnostico "$?" "$LINENO"' ERR
trap 'adb emu kill >/dev/null 2>&1 || true' EXIT

original=com.techmarx.perfiles.studio
variant=com.techmarx.perfiles.studio.unificado
bundle="/sdcard/Download/VIDGEMSKILL Unificado"
printf '%s  %s\n' "$APK_SHA256" "$APK" "$GUIDE_SHA256" VIDGEMSKILL.md | sha256sum -c
apksigner verify --verbose --print-certs "$APK" > "$qa_dir/firma.txt"
grep -F 'Verified using v3 scheme (APK Signature Scheme v3): true' "$qa_dir/firma.txt"
grep -F 'certificate SHA-256 digest: 0e3cb0ed109d9e446e0a238de16d454b6509d6115fb7e38f3b2e728df4da9d8f' "$qa_dir/firma.txt"
aapt dump badging "$APK" | grep -F "name='$variant' versionCode='40' versionName='1.1.2'"
unzip -p "$APK" assets/VIDGEMSKILL.md > "$qa_dir/integrado.md"
cmp VIDGEMSKILL.md "$qa_dir/integrado.md"

phase="preparación del emulador"
sudo setfacl -m "u:$(whoami):rw" /dev/kvm || sudo chown "$(whoami)" /dev/kvm
image='system-images;android-30;google_apis;x86_64'
sdkmanager "$image" "emulator" > "$qa_dir/sdk.log" 2>&1 || { tail -30 "$qa_dir/sdk.log"; exit 1; }
avdmanager create avd --force --name vidgem-unificado --package "$image" --device pixel_6 <<< no
phase="arranque de Android 11"
adb start-server
emulator @vidgem-unificado -no-window -no-audio -port 5554 -no-snapshot -no-boot-anim \
  -gpu swiftshader_indirect -accel on -camera-back none -camera-front none -cores 2 -memory 3200 > "$qa_dir/emulator.log" 2>&1 &
if ! timeout 240 bash -c 'adb wait-for-device; until [[ "$(adb shell getprop sys.boot_completed | tr -d "\r")" == 1 ]]; do sleep 2; done'; then
  diagnostico 1 "$LINENO"
  exit 1
fi
adb shell input keyevent 82
phase="instalación y arranque en paralelo"
adb install --no-streaming VIDGEM-PRO-1.1.1.apk
adb install --no-streaming "$APK"
for app in "$original" "$variant"; do
  adb shell pm path "$app" | grep '^package:'
  adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p "$app" | tr -d '\r' | tee "$qa_dir/inicio"
  grep -Fx 'Status: ok' "$qa_dir/inicio"
  sleep 3
  adb shell pidof "$app"
done

# Prueba la pantalla de adjuntos real sin abrirla a otras apps en el manifiesto.
phase="apertura de la pantalla de adjuntos"
adb root
adb wait-for-device
test "$(adb shell id -u | tr -d '\r')" = 0
adb shell svc wifi disable
adb shell svc data disable
adb shell am start -W -n "$variant/com.techmarx.perfiles.VidgemAttach" | tr -d '\r' | tee "$qa_dir/adjuntar"
grep -Fx 'Status: ok' "$qa_dir/adjuntar"
phase="exportación sin Internet"
for intento in {1..50}; do
  if adb exec-out "cat '$bundle/VIDGEMSKILL.md'" > "$qa_dir/exportado.md" 2>/dev/null && cmp -s VIDGEMSKILL.md "$qa_dir/exportado.md"; then
    break
  fi
  sleep 2
done
if ! cmp -s VIDGEMSKILL.md "$qa_dir/exportado.md"; then
  adb shell "ls -la '$bundle'" || true
  adb logcat -b crash -d | tail -55
  diagnostico 1 "$LINENO"
  exit 1
fi
lista=$(adb shell "find '$bundle' -maxdepth 1 -type f -print" | tr -d '\r')
test "$lista" = "$bundle/VIDGEMSKILL.md"
phase="reapertura y comprobación de duplicados"
adb shell am force-stop "$variant"
adb shell am start -W -n "$variant/com.techmarx.perfiles.VidgemAttach" | tr -d '\r' | tee "$qa_dir/reabrir"
grep -Fx 'Status: ok' "$qa_dir/reabrir"
sleep 5
adb exec-out "cat '$bundle/VIDGEMSKILL.md'" > "$qa_dir/reabierto.md"
cmp VIDGEMSKILL.md "$qa_dir/reabierto.md"
test "$(adb shell "find '$bundle' -maxdepth 1 -type f -print" | tr -d '\r')" = "$bundle/VIDGEMSKILL.md"
if adb logcat -b crash -d | grep -F "Process: $variant,"; then
  adb logcat -b crash -d | tail -55
  diagnostico 1 "$LINENO"
  exit 1
fi
printf '%s\n' 'Las dos apps se instalaron en paralelo. La variante exportó un solo Markdown, idéntico al publicado.'
