#!/usr/bin/env python3
"""매일 문제 자동 추가 스크립트

하는 일
 1. question-bank.json 에서 아직 안 쓴 문제 5개를 꺼냅니다.
 2. 내일(한국 시간) 날짜의 세트로 questions.json 에 추가합니다.
 3. build.py 로 index.html · days/ · sitemap.xml 을 다시 만들고 git commit & push 합니다.

사용법
  python3 scripts/daily_update.py              # 내일 날짜로 추가 + 빌드 + 커밋 + 푸시
  python3 scripts/daily_update.py --dry-run    # 미리보기만 (파일 변경 없음)
  python3 scripts/daily_update.py --no-push    # 커밋까지만
  python3 scripts/daily_update.py --date 2026-12-20 --count 5

같은 날짜 세트가 이미 있으면 아무 것도 하지 않고 종료합니다(중복 실행 안전).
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
    0: "일요일 밤 생각",
    1: "월요일 직장인",
    2: "화요일 점심시간",
    3: "수요일 야근",
    4: "목요일 회식",
    5: "금요일 퇴근길",
    6: "주말 계획",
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


target_date = value("--date") or (datetime.now(KST) + timedelta(days=1)).strftime("%Y-%m-%d")

data = read_json("questions.json")
bank = read_json("question-bank.json")

existing = next((s for s in data.get("sets", []) if s["date"] == target_date), None)
if existing:
    print(f"[skip] {target_date} 세트가 이미 있습니다 ({len(existing['questions'])}문제). 추가할 것이 없습니다.")
    sys.exit(0)

used = {q["id"] for s in data.get("sets", []) for q in s["questions"]}
pool = [q for q in bank.get("questions", []) if q["id"] not in used]

if len(pool) < COUNT:
    print(
        f"[문제 부족] 예비 문제가 {len(pool)}개뿐입니다. question-bank.json 에 문제를 더 채워 주세요. (필요: {COUNT}개)",
        file=sys.stderr,
    )
    sys.exit(2)

picked = [dict(q) for q in pool[:COUNT]]
for i, q in enumerate(picked, 1):
    q["id"] = f"{target_date}-{i}"

weekday = datetime.strptime(target_date, "%Y-%m-%d").weekday()
theme = THEMES.get(weekday, "오늘의 밸런스")

print(f"[추가] {target_date} ({theme}) {COUNT}문제")
for i, q in enumerate(picked, 1):
    print(f"  {i}. [{q['cat']}] {q['q']}")
print(f"[남는 예비 문제] {len(pool) - COUNT}개")

if DRY:
    print("[dry-run] 파일을 쓰지 않았습니다.")
    sys.exit(0)

data["sets"] = sorted(
    list(data.get("sets", [])) + [{"date": target_date, "theme": theme, "questions": picked}],
    key=lambda s: s["date"],
)
write_json("questions.json", data)

run([sys.executable, "scripts/build.py"])

run(["git", "add", "-A"])
msg = f"chore(questions): {target_date} 밸런스 문제 {COUNT}개 추가 ({theme})"
r = subprocess.run(["git", "commit", "-m", msg], cwd=ROOT)
if r.returncode != 0:
    print("[git] 커밋 실패(변경 사항이 없을 수 있습니다)", file=sys.stderr)
    sys.exit(r.returncode)

if NO_PUSH:
    print("[git] 커밋만 했습니다 (--no-push).")
    sys.exit(0)

run(["git", "push", "origin", "HEAD:main"])
print(
    f"[완료] {target_date} 문제가 https://suface0-coder.github.io/Today-balance/ 에 반영됩니다 (1~2분 소요)."
)
