#!/bin/bash
# 从 examples/样例-*.pptx 重新渲染 media/slides/ 预览图（需要 LibreOffice soffice + poppler pdftoppm）
set -euo pipefail
cd "$(dirname "$0")"
command -v soffice >/dev/null || { echo "需要 LibreOffice (soffice)"; exit 1; }
command -v pdftoppm >/dev/null || { echo "需要 poppler (pdftoppm)"; exit 1; }
TMP=$(mktemp -d /tmp/d24render.XXXXXX)
# 系统没有微软雅黑时，让 fontconfig 回退到 Noto Sans CJK SC（网页说明里写明了这一点）
if ! fc-list 2>/dev/null | grep -qi "Microsoft YaHei"; then
  for base in /opt/homebrew/etc/fonts/fonts.conf /etc/fonts/fonts.conf; do
    if [ -f "$base" ]; then
      cat > "$TMP/fonts.conf" <<FC
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">$base</include>
  <match target="pattern">
    <test qual="any" name="family"><string>Microsoft YaHei</string></test>
    <edit name="family" mode="assign" binding="strong"><string>Noto Sans CJK SC</string></edit>
  </match>
</fontconfig>
FC
      export FONTCONFIG_FILE="$TMP/fonts.conf"
      break
    fi
  done
fi
mkdir -p media/slides
for k in promo review kickoff; do
  soffice -env:UserInstallation=file://$TMP/lo --headless --convert-to pdf --outdir "$TMP" "examples/样例-$k.pptx" >/dev/null 2>&1
  pdftoppm -jpeg -jpegopt quality=86 -scale-to 1440 "$TMP/样例-$k.pdf" "media/slides/$k"
done
rm -rf "$TMP"
echo "rendered media/slides/*.jpg"
