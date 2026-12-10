#!/usr/bin/env python3
"""매일 문제 자동 추가 스크립트

하는 일
 1. 오늘(한국 시간) 세트가 없으면 question-bank.json 에서 5문제를 꺼내 오늘 날짜로 추가합니다.
 2. 내일 세트가 없으면 같은 방식으로 내일 날짜 세트도 미리 만들어 둡니다. 3. build.py 로 index.html · days/ · sitemap.xml 을 다시 만들고 git commit & push 합니다.

사용법
  python3 scripts/daily_update.py              # 오늘+내일 세트 보장 → 빌드 → 커밋 → 푸시
  python3 scripts/daily_update.py --dry-run    # 미리보기만 (파일 변경 없음)
  python3 scripts/daily_update.py --no-push    # 커밋까지만
  python3 scripts/daily_update.py --date 2026-12-20   # 특정 날짜 세트만 추가

이미 있는 날짜는 건드리지 않으므로 하루에 여러 번 실행해도 안전합니다.
예비 문제가 모자라면 아무 것도 쓰지 않고 종료 코드 2로 끝납니다.
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = timezone(timedelta(hours=9))

args = sys.argv[1:]


def flag(name):
    return name in args


def value(name, default=None):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return default


DRY = flag("--dry-run")
NO_PUSH = flag("--no-push")
COUNT = int(value("--count", "5"))

THEMES = {
    0: "월요일 직장인",
    1: "화요일 점심시간",
    2: "수요일 야근",
    3: "목요일 회식",
    4: "금요일 퇴근길",
    5: "주말 계획",
    6: "일요일 밤 생각",
}


def read_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def write_json(rel, obj):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        print(f"실패: {' '.join(cmd)}", file=sys.stderr)
        sys.exit(r.returncode)


now = datetime.now(KST)
today = now.strftime("%Y-%m-%d")
tomorrow = (now + timedelta(days=1)).strftime("%Y-%m-%d")
explicit = value("--date")
targets = [explicit] if explicit else [today, tomorrow]

data = read_json("questions.json")
bank = read_json("question-bank.json")
sets = list(data.get("sets", []))
existing_dates = {s["date"] for s in sets}

needed = [d for d in targets if d not in existing_dates]
if not needed:
    print(f"[skip] {', '.join(targets)} 세트가 이미 있습니다. 추가할 것이 없습니다.")
    sys.exit(0)

# 이미 쓴 문제는 bankId(원래 id) 또는 질문 문장으로 판별합니다.
# 예전 세트는 bankId가 없으므로 문장 비교가 확실합니다.
used_ids = {q.get("bankId") or q["id"] for s in sets for q in s["questions"]}
used_texts = {q["q"].strip() for s in sets for q in s["questions"]}
pool = [
    q
    for q in bank.get("questions", [])
    if q["id"] not in used_ids and q["q"].strip() not in used_texts
]
need_count = COUNT * len(needed)

if len(pool) < need_count:
    print(
        f"[문제 부족] 예비 문제가 {len(pool)}개뿐입니다. "
        f"{', '.join(needed)} 세트에 {need_count}개가 필요합니다. "
        "question-bank.json 에 문제를 더 채워 주세요.",
        file=sys.stderr,
    )
    sys.exit(2)

cursor = 0
for date in needed:
    picked = [dict(q) for q in pool[cursor : cursor + COUNT]]
    cursor += COUNT
    for i, q in enumerate(picked, 1):
        q["bankId"] = q["id"]
        q["id"] = f"{date}-{i}"
    weekday = datetime.strptime(date, "%Y-%m-%d").weekday()
    theme = THEMES.get(weekday, "오늘의 밸런스")
    print(f"[추가] {date} ({theme}) {COUNT}문제")
    for i, q in enumerate(picked, 1):
        print(f"  {i}. [{q['cat']}] {q['q']}")
    sets.append({"date": date, "theme": theme, "questions": picked})

print(f"[남는 예비 문제] {len(pool) - need_count}개")

if DRY:
    print("[dry-run] 파일을 쓰지 않았습니다.")
    sys.exit(0)

data["sets"] = sorted(sets, key=lambda s: s["date"])
write_json("questions.json", data)

run([sys.executable, "scripts/build.py"])

run(["git", "add", "-A"])
msg = f"chore(questions): {'/'.join(needed)} 밸런스 문제 추가"
r = subprocess.run(["git", "commit", "-m", msg], cwd=ROOT)
if r.returncode != 0:
    print("[git] 커밋 실패(변경 사항이 없을 수 있습니다)", file=sys.stderr)
    sys.exit(r.returncode)

if NO_PUSH:
    print("[git] 커밋만 했습니다 (--no-push).")
    sys.exit(0)

run(["git", "push", "origin", "HEAD:main"])
print(f"[완료] {'/'.join(needed)} 문제가 https://suface0-coder.github.io/Today-balance/ 에 반영됩니다 (1~2분 소요).")
