#!/usr/bin/env python3
"""잡부스웍스 웹사이트 — 배포 주소 치환 + 검증.

사용:
  python3 finalize_site.py --check                                # 지금 상태 점검만
  python3 finalize_site.py --url https://yoonbeomkim.github.io/works   # 주소 치환 후 점검

--url 은 index.html / sitemap.xml / robots.txt / llms.txt 의 __SITE_URL__ 을 실제 주소로 바꿉니다.
끝의 / 는 자동으로 정리합니다. (예: https://yoonbeomkim.github.io/works/)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOKEN = "__SITE_URL__"
SITE_FILES = ["index.html", "sitemap.xml", "robots.txt", "llms.txt"]

# 절대 들어가면 안 되는 값 (개인번호)
FORBIDDEN = [
    "010-3161-8989", "01031618989", "010 3161 8989",
    "010-3922-2323", "01039222323", "010 3922 2323",
]

# 다른 상호 이름은 공개 저장소에 적지 않습니다.
# 저장소에 올리지 않는 forbidden-extra.txt(.gitignore 등록)에 한 줄에 한 개씩 적으면 함께 검사합니다.
EXTRA_FILE = ROOT / "forbidden-extra.txt"
if EXTRA_FILE.exists():
    FORBIDDEN += [
        w.strip()
        for w in EXTRA_FILE.read_text(encoding="utf-8").splitlines()
        if w.strip() and not w.startswith("#")
    ]

errors: list[str] = []
warns: list[str] = []


def out(msg: str) -> None:
    print(msg)


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def strip_tags(s: str) -> str:
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"\s+", "", s)


def normalize(s: str) -> str:
    return re.sub(r"\s+", "", s)


def substitute(url: str) -> int:
    url = url.strip().rstrip("/")
    if not re.fullmatch(r"https?://[A-Za-z0-9.\-]+(:\d+)?(/[^\s\"'<>]+)?", url):
        sys.exit(f"주소 형식이 올바르지 않습니다: {url}")
    total = 0
    for name in SITE_FILES:
        p = ROOT / name
        text = p.read_text(encoding="utf-8")
        n = text.count(TOKEN)
        if n:
            p.write_text(text.replace(TOKEN, url), encoding="utf-8")
            total += n
    out(f"주소 치환 {total}곳 → {url}")
    return total


def check_local_links(html: str) -> None:
    refs = re.findall(r'(?:src|href)="([^"]+)"', html)
    for ref in set(refs):
        if ref.startswith(("http://", "https://", "#", "tel:", "mailto:", "data:")):
            continue
        target = ROOT / ref.split("#")[0].split("?")[0]
        if not target.exists():
            errors.append(f"가리키는 파일이 없습니다: {ref}")


def check_html() -> tuple[str, dict]:
    html = read("index.html")

    if html.count("<h1") != 1:
        errors.append(f"<h1> 개수가 {html.count('<h1')}개입니다 (1개여야 함)")

    title = re.search(r"<title>(.*?)</title>", html, re.S)
    if not title:
        errors.append("<title> 없음")
        title_text = ""
    else:
        title_text = title.group(1).strip()
        if not (15 <= len(title_text) <= 45):
            warns.append(f"<title> 길이 {len(title_text)}자 — 20~35자 권장: {title_text}")

    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    if not desc:
        errors.append("meta description 없음")
    else:
        dl = len(desc.group(1))
        if not (70 <= dl <= 170):
            warns.append(f"description 길이 {dl}자 — 80~155자 권장")

    for tag in ['property="og:title"', 'property="og:description"', 'property="og:image"',
                'property="og:type"', 'property="og:url"', 'name="twitter:card"',
                'rel="canonical"', 'name="robots"', 'name="keywords"']:
        if tag not in html:
            errors.append(f"필수 메타 없음: {tag}")

    check_local_links(html)

    # JSON-LD
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    if not blocks:
        errors.append("JSON-LD 없음")
        return html, {}

    types: list[str] = []
    faq: list[tuple[str, str]] = []
    for block in blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError as exc:
            errors.append(f"JSON-LD 문법 오류: {exc}")
            continue
        nodes = data.get("@graph", [data])
        for node in nodes:
            t = node.get("@type")
            types.append(t if isinstance(t, str) else "/".join(t))
            if t == "FAQPage":
                for item in node.get("mainEntity", []):
                    faq.append((item.get("name", ""), item.get("acceptedAnswer", {}).get("text", "")))
            if t in ("HomeAndConstructionBusiness", "LocalBusiness"):
                if node.get("telephone") != "0507-1454-8990":
                    errors.append(f"JSON-LD 전화번호가 0507-1454-8990이 아닙니다: {node.get('telephone')}")
                if not node.get("address"):
                    errors.append("JSON-LD 주소 없음")

    if not any(t in ("HomeAndConstructionBusiness", "LocalBusiness") for t in types):
        errors.append("JSON-LD에 사업장(LocalBusiness/HomeAndConstructionBusiness) 없음")
    if "FAQPage" not in types:
        errors.append("JSON-LD에 FAQPage 없음")
    if not (5 <= len(faq) <= 10):
        warns.append(f"FAQ 문항 {len(faq)}개 — 5~6개 권장")

    # 본문 FAQ와 JSON-LD 문구 일치 확인
    body = normalize(strip_tags(html))
    for q, a in faq:
        if normalize(q) not in body:
            errors.append(f"본문에 없는 FAQ 질문: {q}")
        if normalize(a)[:60] not in body:
            errors.append(f"본문과 다른 FAQ 답변: {q}")

    out(f"  제목: {title_text}")
    out(f"  구조화 데이터: {', '.join(types)}")
    out(f"  FAQ 문항: {len(faq)}개 (본문 일치 확인)")
    return html, {"title": title_text, "types": types, "faq": faq}


def check_auxiliary() -> None:
    for name in SITE_FILES[1:]:
        text = read(name)
        if TOKEN in text:
            warns.append(f"{name} 에 아직 __SITE_URL__ 이 남아 있습니다")
        if name != "llms.txt" and "201" not in text and "sitemap" not in text:
            pass
    robots = read("robots.txt")
    if "Sitemap:" not in robots:
        errors.append("robots.txt 에 Sitemap 줄이 없습니다")
    if not re.search(r"User-agent: \*", robots):
        errors.append("robots.txt 에 User-agent: * 가 없습니다")

    sitemap = read("sitemap.xml")
    if sitemap.count("<loc>") < 1:
        errors.append("sitemap.xml 에 <loc> 이 없습니다")
    for loc in re.findall(r"<loc>(.*?)</loc>", sitemap):
        if TOKEN in loc:
            warns.append("sitemap.xml 의 loc 이 아직 치환되지 않았습니다")
            break
        if not loc.startswith("http"):
            errors.append(f"sitemap.xml loc 가 절대주소가 아닙니다: {loc}")

    llms = read("llms.txt")
    for key in ("0507-1454-8990", "제주시", "서귀포시", "옥상", "욕실", "누수", "철거"):
        if key not in llms:
            warns.append(f"llms.txt 에 '{key}' 언급이 없습니다")


def check_forbidden() -> None:
    for name in SITE_FILES + ["README-배포.md"]:
        p = ROOT / name
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        for bad in FORBIDDEN:
            if bad in text:
                # README 는 '쓰지 말 것' 설명용으로만 예외
                if name == "README-배포.md" and text.count(bad) <= 2:
                    continue
                errors.append(f"{name} 에 금지 값이 들어 있습니다: {bad}")


def remaining_tokens() -> None:
    left = sum(read(n).count(TOKEN) for n in SITE_FILES)
    if left:
        warns.append(f"아직 치환되지 않은 __SITE_URL__ {left}곳")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", help="배포 주소 (예: https://yoonbeomkim.github.io/works)")
    ap.add_argument("--check", action="store_true", help="치환 없이 점검만")
    args = ap.parse_args()

    if args.url:
        substitute(args.url)

    out("\n[검증]")
    check_html()
    check_auxiliary()
    check_forbidden()
    if not args.check:
        remaining_tokens()

    if warns:
        out("\n주의:")
        for w in warns:
            out(f"  · {w}")
    if errors:
        out("\n오류:")
        for e in errors:
            out(f"  ✗ {e}")
        return 1
    out("\n모든 필수 항목 통과 ✓")
    return 0


if __name__ == "__main__":
    sys.exit(main())
