#!/usr/bin/env bash
set -Eeuo pipefail
fase=validacion
trap 'rc=$?; printf "::error::Falló %s en la línea %s (código %s).\n" "$fase" "$LINENO" "$rc"' ERR
repo=TecMarcX/VIDGEMSKILL
tag=v1.1.3
out=$(mktemp -d)
apk_name=VIDGEM-PRO-1.1.3-Unificado.apk
cp VIDGEMSKILL.md VIDGEM-PRO-1.1.2-Windows-x64.exe assets/VIDGEMSKILL-v1.1.3-Activos.zip "$APK" "$out/"
cd "$out"

printf '%s  %s\n' "$APK_SHA256" "$apk_name" "$GUIDE_SHA256" VIDGEMSKILL.md | sha256sum -c
sha256sum VIDGEMSKILL.md VIDGEM-PRO-1.1.2-Windows-x64.exe "$apk_name" VIDGEMSKILL-v1.1.3-Activos.zip > SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt
if unzip -Z1 VIDGEMSKILL-v1.1.3-Activos.zip | grep -iE '(^|/)lectura\.(txt|md)$'; then
  exit 1
fi

cat > notas.md <<'MARKDOWN'
## Descargas

| Archivo | Contenido |
| --- | --- |
| [VIDGEMSKILL.md](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.3/VIDGEMSKILL.md) | Único Markdown para adjuntar. Incluye la lectura, el cuadro de timing, los ejemplos y los 67 recursos. |
| [VIDGEM PRO Unificado para Android · APK 1.1.3](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.3/VIDGEM-PRO-1.1.3-Unificado.apk) | Instalación en paralelo. **Actualizar MD** descarga únicamente VIDGEMSKILL.md a Descargas → VIDGEMSKILL Unificado. |
| [VIDGEM PRO para Windows · EXE 1.1.2](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.3/VIDGEM-PRO-1.1.2-Windows-x64.exe) | Binario firmado. Incluye la guía 1.1.2 de fábrica y usa el mismo archivo VIDGEMSKILL.md para la actualización. |
| [Paquete opcional de recursos](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.3/VIDGEMSKILL-v1.1.3-Activos.zip) | Guía, modelos, texturas y efectos de sonido. |
| [SHA256SUMS.txt](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.3/SHA256SUMS.txt) | Sumas SHA-256 de las cuatro descargas. |

El cuadro de timing obliga a medir la señal audible en el MP4 y a mostrar el cambio reconocible en el primer PTS compatible con el maestro. Un cuadro temprano o tarde bloquea la entrega. La compuerta final aplica los cinco pases al mismo MP4.
MARKDOWN

fase=verificar-borrador
release="repos/$repo/releases/507902763"
test "$(gh api "$release" --jq .tag_name)" = "$tag"
test "$(gh api "repos/$repo/git/ref/tags/$tag" --jq .object.sha)" = ee7afd2e2f0812df2f601fe8db002bceddf64779
fase=adjuntar
for name in VIDGEMSKILL.md VIDGEM-PRO-1.1.2-Windows-x64.exe "$apk_name" VIDGEMSKILL-v1.1.3-Activos.zip SHA256SUMS.txt; do
  expected="sha256:$(sha256sum "$name" | cut -d' ' -f1)"
  actual="$(gh api "$release" --jq ".assets[] | select(.name == \"$name\") | .digest")"
  if [[ -z "$actual" ]]; then
    curl --fail-with-body --silent --show-error --max-time 120 \
      --header "Authorization: Bearer $GH_TOKEN" --header 'Content-Type: application/octet-stream' \
      --data-binary "@$name" "https://uploads.github.com/repos/$repo/releases/507902763/assets?name=$name" \
      --output "respuesta-$name.json"
  fi
  test "$(gh api "$release" --jq ".assets[] | select(.name == \"$name\") | .digest")" = "$expected"
done
fase=publicar-borrador
gh api --method PATCH "$release" --field draft=false --raw-field make_latest=true --field body=@notas.md --jq .html_url
fase=retirar-lectura-anterior

# Retira también el adjunto de lectura que quedó en la publicación anterior.
old=507710820
prior="repos/$repo/releases/$old"
lectura_id="$(gh api "$prior" --jq '.assets[] | select(.name == "LECTURA.txt") | .id')"
if [[ -n "$lectura_id" ]]; then
  mkdir anteriores
  gh release download v1.1.2 --pattern SHA256SUMS.txt --dir anteriores --repo "$repo"
  mv anteriores/SHA256SUMS.txt anteriores/sumas-originales.txt
  awk '$2 != "LECTURA.txt"' anteriores/sumas-originales.txt > anteriores/SHA256SUMS.txt
  # Antes de retirar el adjunto, comprueba que el manifiesto conserva los hashes restantes.
  test "$(wc -l < anteriores/SHA256SUMS.txt)" -eq 4
  while read -r hash name; do
    test "$(gh api "$prior" --jq ".assets[] | select(.name == \"$name\") | .digest")" = "sha256:$hash"
  done < anteriores/SHA256SUMS.txt
  gh release upload v1.1.2 anteriores/SHA256SUMS.txt --clobber --repo "$repo"
  gh api --method DELETE "repos/$repo/releases/assets/$lectura_id"
  gh api "$prior" --jq .body | sed '/^| \[LECTURA\.txt\]/d; s/las cinco descargas/las cuatro descargas/' > anteriores/notas.md
  gh api --method PATCH "$prior" --field body=@anteriores/notas.md --jq .html_url
fi
