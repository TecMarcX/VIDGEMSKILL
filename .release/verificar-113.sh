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
aapt dump badging "$APK" | grep -F "name='$variant' versionCode='41' versionName='1.1.3'"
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
phase="instalación de las dos ediciones"
old="$qa_dir/VIDGEM-PRO-1.1.2-Unificado.apk"
curl --fail --silent --show-error --location --retry 2 \
  "https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.2/VIDGEM-PRO-1.1.2-Unificado.apk" --output "$old"
printf 'b87ce0fcfda26068b36c841f5906c5503ad60c6e900f1a1d34c3c5cc38e69ceb  %s\n' "$old" | sha256sum -c
unzip -p "$old" assets/VIDGEMSKILL.md > "$qa_dir/anterior.md"
adb install --no-streaming VIDGEM-PRO-1.1.1.apk
adb install --no-streaming "$old"
for app in "$original" "$variant"; do
  adb shell pm path "$app" | grep '^package:'
done
adb root
adb wait-for-device
test "$(adb shell id -u | tr -d '\r')" = 0

exportar_y_comparar() {
  local esperado=$1
  adb shell am force-stop "$variant"
  adb shell am start -W -n "$variant/com.techmarx.perfiles.VidgemAttach" | tr -d '\r' | tee "$qa_dir/vista"
  grep -Fx 'Status: ok' "$qa_dir/vista"
  local intento
  for intento in {1..55}; do
    if adb exec-out "cat '$bundle/VIDGEMSKILL.md'" > "$qa_dir/en-dispositivo.md" 2>/dev/null &&
        cmp -s "$esperado" "$qa_dir/en-dispositivo.md"; then
      break
    fi
    sleep 2
  done
  if ! cmp -s "$esperado" "$qa_dir/en-dispositivo.md"; then
    adb shell "ls -la '$bundle'" || true
    adb logcat -b crash -d | tail -35
    return 1
  fi
  test "$(adb shell "find '$bundle' -maxdepth 1 -type f -print" | tr -d '\r')" = "$bundle/VIDGEMSKILL.md"
}

phase="conservar una guía 1.1.2 existente"
adb shell svc wifi disable
adb shell svc data disable
exportar_y_comparar "$qa_dir/anterior.md"
adb install -r --no-streaming "$APK"
adb shell dumpsys package "$variant" | grep -m 1 -F 'versionName=1.1.3'
test "$(adb shell pm path "$original")"
adb exec-out "cat '$bundle/VIDGEMSKILL.md'" > "$qa_dir/antes.md"
cmp "$qa_dir/anterior.md" "$qa_dir/antes.md"

phase="actualización del único Markdown desde GitHub"
curl --fail --silent --show-error --location --retry 2 \
  "https://raw.githubusercontent.com/TecMarcX/VIDGEMSKILL/main/VIDGEMSKILL.md" --output "$qa_dir/canonico.md"
cmp VIDGEMSKILL.md "$qa_dir/canonico.md"
adb shell svc wifi enable
adb shell svc data enable
sleep 10
exportar_y_comparar VIDGEMSKILL.md
confirmed=no
for intento in {1..6}; do
  if adb shell uiautomator dump /sdcard/vidgem-verificacion.xml >/dev/null 2>&1; then
    adb exec-out cat /sdcard/vidgem-verificacion.xml > "$qa_dir/vista.xml"
    if grep -Eq 'VIDGEMSKILL\.md (actualizado|al d.a|updated|is up to date)' "$qa_dir/vista.xml"; then
      confirmed=si
      break
    fi
  fi
  sleep 2
done
test "$confirmed" = si

phase="reutilización de la guía sin conexión"
adb shell svc wifi disable
adb shell svc data disable
exportar_y_comparar VIDGEMSKILL.md
if adb logcat -b crash -d | grep -F "Process: $variant,"; then
  adb logcat -b crash -d | tail -55
  exit 1
fi
printf '%s\n' 'La app actualizó solo VIDGEMSKILL.md desde GitHub y lo conservó al volver a abrirla sin conexión.'
