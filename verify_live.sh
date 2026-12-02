#!/usr/bin/env bash
# 배포 직후 실제 공개 주소 점검 (GitHub Pages 켠 뒤 실행)
# 사용: ./verify_live.sh [사이트주소]
BASE="${1:-https://yoonbeomkim.github.io/works}"

echo "== HTTP 상태 =="
for p in / /robots.txt /sitemap.xml /llms.txt /favicon.svg /apple-touch-icon.png /img/og-image.jpg /img/slide-roof.jpg; do
  code=$(curl -s -L -o /dev/null -w '%{http_code}' --max-time 25 "$BASE$p")
  printf '%s  %s%s\n' "$code" "$BASE" "$p"
done

echo
echo "== 색인용 태그 =="
curl -s -L --max-time 25 "$BASE/" | grep -oE '<title>[^<]*</title>|rel="canonical" href="[^"]*"|property="og:image" content="[^"]*"|"@type": ?"FAQPage"' | sort -u

echo
echo "== robots.txt =="
curl -s -L --max-time 25 "$BASE/robots.txt" | grep -E 'User-agent: \*|Sitemap:'
