# 잡부스웍스 공식 홈페이지 (공개 웹 배포판)

제주 누수 피해 복구 · 욕실 리모델링 · 옥상·외벽 방수 · 철거·도장 · 상가·사무실 유리 파티션 — **잡부스웍스(JABOOS WORKS)** 공개 홈페이지입니다.
Pickle 미니앱(`mini-apps/jaboosworks/`)의 최신 디자인을 그대로 쓰되, 검색엔진·AI 검색이 읽을 수 있도록
SEO/GEO(구조화 데이터·FAQ·사이트맵)를 더한 **정적 사이트 빌드**입니다. 미니앱 원본은 건드리지 않았습니다.

- 공개 주소: **https://yoonbeomkim.github.io/works/**
- 저장소: https://github.com/YoonbeomKim/works
- 호스팅: GitHub Pages (무료, `main` 브랜치 루트)

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| `index.html` | 홈페이지 본문 + `<head>` 메타(SEO·Open Graph·Twitter) + JSON-LD 구조화 데이터 |
| `qr.html` | 명함 QR용 간단 소개 페이지(링크트리형): 채널 바로가기·소비자 자료·사연 메일·무료 사진 진단 |

### 2026-12-24 추가: 상가·사무실 공간 구축(유리 파티션)

- 사업분야(Five 공정)에 `05 / OFFICE & PARTITION` 카드를 추가하고, `#space` 섹션(`상가·사무실 공간 구축, 파티션 하나로 끝내지 않습니다`)을 신설했습니다.
- 파티션 상세 안내 버튼은 `https://yoonbeomkim.github.io/crossplan-jeju/` (크로스플랜 제주점 안내 페이지)로 연결됩니다.
- 카드·본문·JSON-LD·`llms.txt`의 파티션 키워드는 크로스플랜 제품·잡부스웍스 시공 문구로만 쓰고, 다른 업체·다른 상호 이름은 넣지 않습니다.
| `img/` | 시공 사진 8장 + `og-image.jpg`(1200×630 공유 카드) |
| `favicon.svg`, `apple-touch-icon.png` | 아이콘 |
| `robots.txt` | 전체 허용 + Sitemap 안내 + AI 크롤러(GPTBot·ClaudeBot·PerplexityBot 등) 명시 허용 |
| `sitemap.xml` | 페이지 1개 + 이미지 사이트맵(사진 9장) |
| `llms.txt` | AI 검색엔진용 요약(사업 정보·서비스·지역·FAQ·연락처) |
| `finalize_site.py` | 배포 주소 일괄 치환 + 검증 스크립트 |
| `build_assets.py` | OG 이미지·터치 아이콘 다시 만들기 |
| `.nojekyll` | GitHub Pages의 Jekyll 처리를 끔(정적 파일 그대로 배포) |

## 적용된 검색·AI 검색 항목

- `<title>` / `description` / `keywords` / `robots`(max-image-preview:large) / canonical / hreflang
- Open Graph(제목·설명·이미지·url·type) + Twitter 카드 → 카카오톡·네이버 블로그 공유 미리보기
- 지역 메타(`geo.region` KR-49, `geo.position`, `ICBM`) — 주소는 애월읍 장소로 332-1
- JSON-LD `@graph`
  - `HomeAndConstructionBusiness` — 상호·대표번호 0507-1454-8990·주소·좌표·사업자번호·개업일·서비스 지역(제주시/서귀포시/애월·한림·조천·구좌·대정·한경)·취급 서비스 5종·공식 채널
  - `WebSite`, `WebPage`
  - `FAQPage` — 8문항, 본문 FAQ 섹션과 문구 완전 일치
- `llms.txt` — ChatGPT·퍼플렉시티 같은 AI 검색이 읽는 요약

## 배포 절차 (이미 완료된 상태)

```bash
cd deliverables/jaboosworks-web
git init -b main
git add -A
git commit -m "잡부스웍스 공개 홈페이지: SEO·AI검색(구조화 데이터·FAQ·사이트맵) 적용"
git remote add origin https://github.com/YoonbeomKim/works.git
git push -u origin main
# GitHub Pages 활성화 (main 브랜치 루트)
gh api --method POST /repos/YoonbeomKim/works/pages -f "source[branch]=main" -f "source[path]=/"
```

## 주소가 바뀔 때 (도메인 연결 · 저장소 이름 변경)

`index.html`·`sitemap.xml`·`robots.txt`·`llms.txt` 의 주소는 전부 한 곳에서 나옵니다. 아래 한 줄이면 끝납니다.

```bash
python3 finalize_site.py --url https://joboothworks.kr
```

치환 후 검증까지 자동으로 돌고, 오류가 있으면 0이 아닌 값으로 끝납니다.
(`--check` 만 주면 치환 없이 점검만 합니다.)

### 고유 도메인(joboothworks.kr 등)을 붙일 때

1. 도메인 구입 후 DNS에 `CNAME  www → yoonbeomkim.github.io`, 루트(`@`)는 A 레코드 4개
   (`185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`).
2. 이 폴더에 `CNAME` 파일을 만들어 도메인만 한 줄로 적고 푸시.
3. GitHub 저장소 → Settings → Pages → Custom domain 입력 → **Enforce HTTPS** 체크.
4. `python3 finalize_site.py --url https://도메인` 실행 후 다시 커밋·푸시.

## 검색엔진 등록 (배포 후 사람이 한 번)

1. **구글 서치 콘솔** (https://search.google.com/search-console)
   - `URL 접두어` 방식으로 `https://yoonbeomkim.github.io/works/` 등록
   - 소유확인은 HTML 태그 방식이 가장 쉬움 → 받은 `<meta name="google-site-verification" ...>` 를
     `index.html` 의 주석 처리된 줄과 바꿔 넣고 푸시 → 확인 클릭
   - Sitemaps 에 `sitemap.xml` 제출
2. **네이버 서치어드바이저** (https://searchadvisor.naver.com)
   - 사이트 등록 → 소유확인(HTML 태그) → `naver-site-verification` 메타 주석을 풀고 코드 입력 → 푸시
   - 요청 → 사이트맵 제출(`sitemap.xml`) → 수집 요청
3. **빙 웹마스터**는 구글 서치 콘솔에서 가져오기로 한 번에 됩니다.

## 내용 수정

- 문구·사진은 `index.html` 과 `img/` 를 고치고 커밋·푸시하면 1~2분 뒤 반영됩니다.
- **FAQ를 고칠 때는 본문(`#faq` 섹션)과 JSON-LD(`FAQPage`)의 문구를 똑같이** 맞춰야 합니다.
  `python3 finalize_site.py --check` 가 두 곳이 어긋나면 오류로 알려줍니다.
- 시공 사례를 새 페이지로 늘리면 `sitemap.xml` 에 `<url>` 블록을 추가합니다.

## 지켜야 할 것

- 외부에 내보내는 번호는 **0507-1454-8990 하나만** 씁니다. 개인 휴대번호는 넣지 않습니다.
- 다른 업체·다른 상호 이름은 이 사이트에 넣지 않습니다. 이 사이트는 잡부스웍스 단독 브랜드입니다.
  이름을 검사 목록에 넣을 때는 저장소에 올리지 않는 `forbidden-extra.txt`(한 줄에 하나)에 적습니다. `python3 finalize_site.py --check` 가 함께 검사합니다.
