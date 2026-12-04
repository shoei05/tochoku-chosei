"""調整さんの出欠表（CSV）から当直表を作る。

使い方:
    python solve_shift.py 出欠表.csv
    python solve_shift.py 出欠表.csv --max 5 --min 1 --gap 2 --out 当直表.csv

条件:
    1. 毎日1人が当直する
    2. 1人あたりの当直回数は --min 回以上 --max 回以下（既定は1〜4回）
    3. 当直と当直のあいだを --gap 日以上あける（既定は2日）
    4. × の日には割り当てない
    5. △ の日はできるだけ避け、回数の差を小さくする
"""
import argparse
import csv
import io
import sys

from pulp import (
    PULP_CBC_CMD,
    LpBinary,
    LpMinimize,
    LpProblem,
    LpStatus,
    LpVariable,
    lpSum,
)

OK = {"◯", "○", "〇", "o", "O"}
MAYBE = {"△", "▲"}
NG = {"×", "✕", "x", "X", ""}


def read_text(path: str) -> str:
    """UTF-8 と Shift_JIS のどちらでも読む。"""
    data = open(path, "rb").read()
    for encoding in ("utf-8-sig", "cp932"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise SystemExit("CSV の文字コードを読み取れませんでした。UTF-8 で保存し直してください。")


def load_answers(path: str):
    """出欠表を読み、(日付の一覧, 名前の一覧, 記号の表) を返す。

    調整さんの CSV は、表の上にイベント名、下にコメントの行が付く。
    ◯△× が並んでいる行だけを日付の行として使う。
    """
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(read_text(path)))]
    marks = OK | MAYBE | (NG - {""})

    def is_day_row(row):
        cells = row[1:]
        return bool(row) and bool(row[0]) and any(c in marks for c in cells) and all(c in marks or c == "" for c in cells)

    first = next((i for i, row in enumerate(rows) if is_day_row(row)), None)
    if first is None or first == 0:
        raise SystemExit("◯△× の行が見つかりませんでした。日程が縦、参加者が横に並んだ CSV を使ってください。")

    names = [name for name in rows[first - 1][1:] if name]
    days, table = [], []
    for row in rows[first:]:
        if not is_day_row(row):
            break
        cells = (row[1:] + [""] * len(names))[: len(names)]
        days.append(row[0])
        table.append(cells)
    return days, names, table


def solve(days, names, table, max_count=4, min_count=1, gap=2, time_limit=30):
    n_days, n_people = len(days), len(names)
    D, P = range(n_days), range(n_people)

    prob = LpProblem("oncall", LpMinimize)
    x = LpVariable.dicts("x", (D, P), cat=LpBinary)
    most = LpVariable("most", lowBound=0, cat="Integer")
    least = LpVariable("least", lowBound=0, cat="Integer")

    # 1. 毎日1人
    for d in D:
        prob += lpSum(x[d][p] for p in P) == 1

    # 2. 1人あたりの回数
    for p in P:
        count = lpSum(x[d][p] for d in D)
        prob += count <= max_count
        prob += count >= min_count
        prob += count <= most
        prob += count >= least

    # 3. 当直のあいだを gap 日以上あける（gap+1 日のうち当直は1回まで）
    for p in P:
        for d in range(n_days - gap):
            prob += lpSum(x[d + k][p] for k in range(gap + 1)) <= 1

    # 4. × の日には割り当てない
    for d in D:
        for p in P:
            if table[d][p] not in OK and table[d][p] not in MAYBE:
                prob += x[d][p] == 0

    # 5. △ の割り当てを少なくし、次に回数の差を小さくする
    maybe_used = lpSum(x[d][p] for d in D for p in P if table[d][p] in MAYBE)
    prob += 10 * maybe_used + (most - least)

    # 制限時間までに見つかった、条件を満たす表を使う
    prob.solve(PULP_CBC_CMD(msg=False, timeLimit=time_limit))
    if LpStatus[prob.status] != "Optimal" or x[0][0].value() is None:
        return None
    return [[round(x[d][p].value()) == 1 for p in P] for d in D]


def explain_failure(days, names, table, max_count, min_count, gap):
    """条件を満たす当直表がないときに、見直す場所を示す。"""
    lines = ["条件を満たす当直表が見つかりませんでした。"]
    empty = [days[d] for d in range(len(days)) if not any(c in OK or c in MAYBE for c in table[d])]
    if empty:
        lines.append("全員が × の日: " + "、".join(empty))
    if len(names) * max_count < len(days):
        lines.append(f"{len(names)}人 × 最大{max_count}回 = {len(names) * max_count}回で、{len(days)}日分に届きません。--max を増やしてください。")
    for p, name in enumerate(names):
        available = sum(1 for d in range(len(days)) if table[d][p] in OK or table[d][p] in MAYBE)
        if available < min_count:
            lines.append(f"{name} さんは入れる日が {available} 日で、最少 {min_count} 回に届きません。")
    if len(lines) == 1:
        lines.append("--max を増やす、--gap を小さくする、--min を 0 にする、のどれかを試してください。")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="調整さんの出欠表から当直表を作る")
    parser.add_argument("csv", help="調整さんからダウンロードした CSV")
    parser.add_argument("--max", type=int, default=4, help="1人あたりの最大回数（既定 4）")
    parser.add_argument("--min", type=int, default=1, help="1人あたりの最少回数（既定 1）")
    parser.add_argument("--gap", type=int, default=2, help="当直と当直のあいだにあける日数（既定 2）")
    parser.add_argument("--out", default="当直表.csv", help="出力ファイル名")
    args = parser.parse_args()

    days, names, table = load_answers(args.csv)
    result = solve(days, names, table, args.max, args.min, args.gap)
    if result is None:
        sys.exit(explain_failure(days, names, table, args.max, args.min, args.gap))

    with open(args.out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["日程", "当直"] + names)
        for d, day in enumerate(days):
            person = names[result[d].index(True)]
            writer.writerow([day, person] + ["◯" if on else "" for on in result[d]])
        writer.writerow(["回数", ""] + [sum(result[d][p] for d in range(len(days))) for p in range(len(names))])

    print(f"{args.out} に保存しました。")
    for p, name in enumerate(names):
        assigned = [days[d] for d in range(len(days)) if result[d][p]]
        maybe = sum(1 for d in range(len(days)) if result[d][p] and table[d][p] in MAYBE)
        note = f"（うち △ {maybe}日）" if maybe else ""
        print(f"{name}: {len(assigned)}回{note} {'、'.join(assigned)}")


if __name__ == "__main__":
    main()
