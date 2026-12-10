#!/usr/bin/env python3
"""오늘의 밸런스 — 정적 빌드 스크립트 (Python 3, 외부 패키지 없음)

questions.json + src/template.html  ->  index.html, days/{날짜}.html, sitemap.xml, robots.txt, 404.html

사용법:
  python3 scripts/build.py           # 빌드
  python3 scripts/build.py --check   # 파일을 쓰지 않고 검증만
"""

import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = timezone(timedelta(hours=9))
CHECK_ONLY = "--check" in sys.argv


def read_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    s = "" if s is None else str(s)
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def date_kr(date):
    y, m, d = (int(x) for x in date.split("-"))
    return f"{y}년 {m}월 {d}일"


def weekday_kr(date):
    names = ["월", "화", "수", "목", "금", "토", "일"]
    y, m, d = (int(x) for x in date.split("-"))
    return names[datetime(y, m, d, 12, tzinfo=KST).weekday()] + "요일"


def kst_today():
    return datetime.now(KST).strftime("%Y-%m-%d")


def ssr_list(qs):
    out = []
    for i, q in enumerate(qs, 1):
        out.append(
            "        <li>\n"
            f"          <h3>Q{i}. {esc(q['q'])}</h3>\n"
            f"          <p class=\"opt\"><b>A.</b> {esc(q['a'])}</p>\n"
            f"          <p class=\"opt\"><b>B.</b> {esc(q['b'])}</p>\n"
            "        </li>"
        )
    return "\n".join(out)


def archive_links(base, archive_sets):
    if not archive_sets:
        return "<p>아직 지난 문제가 없습니다. 내일부터 이 자리에 날짜별 문제가 쌓입니다.</p>"
    items = "\n".join(
        f'        <li><a href="{base}days/{s["date"]}.html">{date_kr(s["date"])} ({len(s["questions"])}문제)</a></li>'
        for s in archive_sets
    )
    return (
        "<p>날짜를 누르면 그날의 밸런스 게임을 그대로 다시 풀 수 있습니다.</p>\n"
        '      <ul class="archive-list">\n'
        f"{items}\n"
        "      </ul>"
    )


def json_ld(base, canonical, site, qs):
    graph = [
        {
            "@type": "WebSite",
            "@id": f"{base}#website",
            "name": site,
            "url": base,
            "description": "매일 바뀌는 한국어 밸런스 게임. 직장·연애·돈·일상 10문제로 한국인 다수파의 선택을 맞혀보는 눈치력 퀴즈.",
            "inLanguage": "ko-KR",
        },
        {
            "@type": "FAQPage",
            "@id": canonical + "#faq",
            "inLanguage": "ko-KR",
            "url": canonical,
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q["q"],
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": (
                            f"정답은 없습니다. A) {q['a']} / B) {q['b']} — "
                            "어느 쪽이 다수파였는지는 게임에서 바로 확인할 수 있습니다."
                        ),
                    },
                }
                for q in qs
            ],
        },
    ]
    body = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return body.replace("<", "\\u003c")


def render(template, base, site, aset, canonical, is_index, archive_sets):
    qs = aset["questions"]
    n = len(qs)
    date_long = date_kr(aset["date"])
    theme = aset.get("theme") or "한국 직장인·연애·돈·일상"

    if is_index:
        title = f"오늘의 밸런스 | {date_long} 밸런스 게임 {n}문제 ({theme})"
        desc = (
            f"{date_long} 오늘의 밸런스 {n}문제. 연애·직장·돈·일상에서 한국인 다수파가 고를 선택지를 "
            "맞혀보세요. 회원가입 없이 바로 시작하고, 결과는 카카오톡·단톡방에 공유할 수 있습니다."
        )
        og_title = f"오늘의 밸런스 — 나 눈치 몇 단? ({date_long})"
    else:
        title = f"{date_long} 밸런스 게임 질문 {n}개 | 오늘의 밸런스"
        desc = (
            f"{date_long}에 나온 밸런스 게임 {n}문제를 다시 풀어보세요. 연애·직장·돈·일상 딜레마에서 "
            "한국인 다수파의 선택을 맞히는 눈치력 퀴즈입니다."
        )
        og_title = f"{date_long} 오늘의 밸런스 {n}문제"
    og_desc = f"직장·연애·돈·일상 {n}문제. 한국인 다수파의 선택을 맞혀보세요. 결과는 카톡으로 공유!"

    payload = {
        "date": aset["date"],
        "theme": aset.get("theme") or "",
        "questions": [
            {
                "id": q["id"],
                "cat": q["cat"],
                "q": q["q"],
                "a": q["a"],
                "b": q["b"],
                "votesA": q["votesA"],
                "votesB": q["votesB"],
                "comment": q.get("comment", ""),
            }
            for q in qs
        ],
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")

    html = template
    replacements = {
        "{{PAGE_TITLE}}": esc(title),
        "{{META_DESC}}": esc(desc),
        "{{CANONICAL}}": canonical,
        "{{OG_TITLE}}": esc(og_title),
        "{{OG_DESC}}": esc(og_desc),
        "{{OG_IMAGE}}": f"{base}og-image.png",
        "{{JSON_LD}}": json_ld(base, canonical, site, qs),
        "{{DATE_KR}}": f"{date_long} ({weekday_kr(aset['date'])})",
        "{{DATE_LONG}}": date_long,
        "{{GAME_COUNT}}": str(n),
        "{{SSR_LIST}}": ssr_list(qs),
        "{{ARCHIVE_LINKS}}": archive_links(base, archive_sets),
        "{{DATE_JSON}}": json.dumps(aset["date"]),
        "{{YEAR}}": str(datetime.now(KST).year),
        "{{DATA_JSON}}": data_json,
    }
    for k, v in replacements.items():
        html = html.replace(k, v)

    left = sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", html)))
    if left:
        raise SystemExit("치환되지 않은 자리표시자: " + ", ".join(left))
    return html


def main():
    data = read_json("questions.json")
    bank = read_json("question-bank.json")
    with open(os.path.join(ROOT, "src/template.html"), encoding="utf-8") as f:
        template = f.read()

    base = data["site"]["baseUrl"].rstrip("/") + "/"
    site = data["site"]["name"]

    sets = [s for s in data.get("sets", []) if s.get("date") and s.get("questions")]
    sets.sort(key=lambda s: s["date"], reverse=True)
    if not sets:
        raise SystemExit("questions.json 에 문제 세트가 없습니다.")

    today = kst_today()
    todays = next((s for s in sets if s["date"] <= today), sets[0])
    archive = [s for s in sets if s["date"] < todays["date"]]
    used_ids = {q.get("bankId") or q["id"] for s in sets for q in s["questions"]}
    used_texts = {q["q"].strip() for s in sets for q in s["questions"]}
    bank_left = len(
        [
            q
            for q in bank.get("questions", [])
            if q["id"] not in used_ids and q["q"].strip() not in used_texts
        ]
    )

    index_html = render(template, base, site, todays, base, True, archive)
    day_pages = [
        (
            f"days/{s['date']}.html",
            render(
                template,
                base,
                site,
                s,
                f"{base}days/{s['date']}.html",
                False,
                [a for a in archive if a["date"] != s["date"]],
            ),
        )
        for s in archive
    ]

    urls = [(base, todays["date"], "1.0")] + [
        (f"{base}days/{s['date']}.html", s["date"], "0.7") for s in archive
    ]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(
            "  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <lastmod>{mod}</lastmod>\n"
            "    <changefreq>daily</changefreq>\n"
            f"    <priority>{prio}</priority>\n"
            "  </url>"
            for loc, mod, prio in urls
        )
        + "\n</urlset>\n"
    )

    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        "# 네이버(Yeti)·구글 검색 로봇 허용\n"
        "User-agent: Yeti\n"
        "Allow: /\n"
        "\n"
        "User-agent: Googlebot\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {base}sitemap.xml\n"
    )

    not_found = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>페이지를 찾을 수 없습니다 | {site}</title>
<meta name="robots" content="noindex" />
<meta http-equiv="refresh" content="2; url={base}" />
<style>body{{font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;background:#fff8f5;color:#1b1918;text-align:center;padding:60px 20px;line-height:1.7}}a{{color:#ff5733}}</style>
</head>
<body>
  <h1>페이지를 찾을 수 없습니다</h1>
  <p>잠시 후 오늘의 밸런스로 이동합니다.</p>
  <p><a href="{base}">지금 바로 가기</a></p>
</body>
</html>
"""

    summary = {
        "ok": True,
        "today": today,
        "todaysDate": todays["date"],
        "questions": len(todays["questions"]),
        "archivePages": len(day_pages),
        "bankLeft": bank_left,
        "sitemapUrls": len(urls),
        "base": base,
    }

    if CHECK_ONLY:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)
    os.makedirs(os.path.join(ROOT, "days"), exist_ok=True)
    for rel, html in day_pages:
        with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
            f.write(html)
    for name, content in (
        ("sitemap.xml", sitemap),
        ("robots.txt", robots),
        ("404.html", not_found),
    ):
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(content)

    print(
        f"빌드 완료: index.html(오늘 {todays['date']}, {len(todays['questions'])}문제), "
        f"지난 문제 {len(day_pages)}개, sitemap URL {len(urls)}개, 예비 문제 {bank_left}개"
    )


if __name__ == "__main__":
    main()
