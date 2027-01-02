#!/usr/bin/env bash
set -euo pipefail
repo=TecMarcX/VIDGEMSKILL
release="repos/$repo/releases/507710820"
apk_name=VIDGEM-PRO-1.1.2-Unificado.apk
out=$(mktemp -d)
mkdir "$out/previo"
cp VIDGEMSKILL.md VIDGEM-PRO-1.1.2-Windows-x64.exe assets/LECTURA.txt \
  assets/VIDGEMSKILL-v1.1.2-Activos.zip "$APK" "$out/"
cd "$out"

test "$(gh api "$release" --jq '.tag_name == "v1.1.2" and (.draft | not)')" = true
digest() {
  gh api "$release" --jq ".assets[] | select(.name == \"$1\") | .digest"
}

for name in VIDGEMSKILL.md LECTURA.txt VIDGEM-PRO-1.1.2-Windows-x64.exe VIDGEMSKILL-v1.1.2-Activos.zip; do
  test "$(digest "$name")" = "sha256:$(sha256sum "$name" | cut -d' ' -f1)"
done
printf '%s  %s\n' "$APK_SHA256" "$apk_name" | sha256sum -c
sha256sum VIDGEMSKILL.md LECTURA.txt VIDGEM-PRO-1.1.2-Windows-x64.exe "$apk_name" \
  VIDGEMSKILL-v1.1.2-Activos.zip > SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt
gh api "$release" --jq .body > notas-originales.md

python3 - <<'PY'
from pathlib import Path

notes = Path("notas-originales.md").read_text()
marker = "| [Paquete de recursos]"
row = ("| [VIDGEM PRO Unificado para Android · APK 1.1.2]"
       "(https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.2/VIDGEM-PRO-1.1.2-Unificado.apk)"
       " | Instalación en paralelo en Android 10 o posterior. Exporta un único `VIDGEMSKILL.md` en `Descargas/VIDGEMSKILL Unificado`. |\n")
if row not in notes:
    assert notes.count(marker) == 1 and "las cuatro descargas" in notes
    notes = notes.replace(marker, row + marker).replace("las cuatro descargas", "las cinco descargas")
Path("notas.md").write_text(notes)
PY

current_apk="$(digest "$apk_name")"
if [[ -z "$current_apk" ]]; then
  gh release upload v1.1.2 "$apk_name" --repo "$repo"
fi
test "$(digest "$apk_name")" = "sha256:$APK_SHA256"
new_checksum="sha256:$(sha256sum SHA256SUMS.txt | cut -d' ' -f1)"
if [[ "$(digest SHA256SUMS.txt)" != "$new_checksum" ]]; then
  gh release download v1.1.2 --pattern SHA256SUMS.txt --dir "$out/previo" --repo "$repo"
  if ! gh release upload v1.1.2 SHA256SUMS.txt --clobber --repo "$repo"; then
    gh release upload v1.1.2 "$out/previo/SHA256SUMS.txt" --clobber --repo "$repo" || true
    exit 1
  fi
fi
test "$(digest SHA256SUMS.txt)" = "$new_checksum"
gh api --method PATCH "$release" --field body=@notas.md --jq .html_url
