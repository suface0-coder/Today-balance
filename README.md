# 오늘의 밸런스 (Today-balance)

매일 바뀌는 한국어 밸런스 게임 — 연애·직장·돈·일상 딜레마 10문제로 **한국인 다수파의 선택**을 맞히는 눈치력 퀴즈.
회원가입 없이 열리는 정적 사이트라 **호스팅 비용 0원**(GitHub Pages)입니다.

- 서비스 주소: https://suface0-coder.github.io/Today-balance/
- 저장소: https://github.com/suface0-coder/Today-balance

## 폴더 구성

| 경로 | 설명 |
| --- | --- |
| `index.html` | **자동 생성 파일** — 오늘 날짜 문제 세트로 빌드된 게임 화면 (SEO·OG·JSON-LD 포함) |
| `days/YYYY-MM-DD.html` | 지난 날짜 문제 아카이브 (검색 유입용, 자동 생성) |
| `sitemap.xml`, `robots.txt` | 네이버·구글 검색 제출용 (자동 생성) |
| `og-image.png` | 카카오톡·X 공유 미리보기 이미지 (1200×630) |
| `questions.json` | **원본 데이터** — 날짜별 문제 세트 |
| `question-bank.json` | 예비 문제 목록 (매일 자동 업데이트가 위에서부터 5개씩 사용) |
| `src/template.html` | HTML 템플릿 (여기를 고치면 디자인·문구가 바뀝니다) |
| `scripts/build.py` | `questions.json` + 템플릿 → `index.html`, `days/`, `sitemap.xml`, `robots.txt`, `404.html` |
| `scripts/daily_update.py` | 오늘 문제 자동 추가 → 빌드 → 커밋 → 푸시 |
| `scripts/make_og_image.py` | `og-image.png` 재생성 |

## 문제 추가하는 법

### 1) 매일 자동 (권장)
```bash
python3 scripts/daily_update.py            # 오늘·내일 세트 보장 + 빌드 + 커밋 + 푸시
python3 scripts/daily_update.py --dry-run  # 미리보기만
```
`question-bank.json` 에서 아직 안 쓴 문제를 꺼내 씁니다. 오늘(한국 시간) 세트가 없으면 먼저 오늘 것을 만들고,
내일 세트도 미리 채워 하루치 버퍼를 유지합니다. 이미 있는 날짜는 건드리지 않아 하루에 여러 번 실행해도 안전합니다.
예비 문제가 모자라면 아무 것도 쓰지 않고 종료 코드 2로 멈추니, 그때 `question-bank.json` 에 문제를 채워 주세요.

### 2) 수동으로 문제 넣기
`questions.json` 의 `sets` 배열에 아래 형식으로 추가한 뒤 빌드합니다.
```json
{
  "date": "2026-12-20",
  "theme": "연말 정산",
  "questions": [
    {
      "id": "2026-12-20-1",
      "cat": "돈 · 연말정산",
      "q": "질문 문장",
      "a": "선택지 A",
      "b": "선택지 B",
      "votesA": 600,
      "votesB": 400,
      "comment": "결과 아래에 보여줄 한 줄 해설"
    }
  ]
}
```
```bash
python3 scripts/build.py       # index.html · days/ · sitemap.xml 재생성
git add -A && git commit -m "chore(questions): 2026-12-20 문제 추가" && git push origin HEAD:main
```

## 배포

`main` 브랜치 루트를 그대로 GitHub Pages로 서빙합니다(빌드 후 파일을 커밋하는 방식).
푸시 후 1~2분이면 https://suface0-coder.github.io/Today-balance/ 에 반영됩니다.

## 검색 유입(SEO) 체크리스트

- [x] `title`·`description`·`og:*`·`canonical` 한국어 메타태그
- [x] 본문에 오늘 문제 10개 텍스트 노출(검색엔진 크롤링용) — `src/template.html` 의 `{{SSR_LIST}}`
- [x] JSON-LD (`WebSite` + `FAQPage`)
- [x] `robots.txt`(네이버 Yeti 허용) · `sitemap.xml` 자동 갱신
- [ ] 네이버 서치어드바이저 사이트 등록 → `sitemap.xml` 제출
- [ ] Google Search Console 등록 → `sitemap.xml` 제출
- [ ] 개인 도메인 연결 시 애드센스/애드핏 심사 신청

## 수익화 메모

광고 자리는 `index.html` 의 `#adSlot` 입니다(빌드 후에도 유지됨). 애드센스·애드핏 스크립트는
`src/template.html` 의 해당 `<div>` 안에 넣고 다시 빌드하세요.
