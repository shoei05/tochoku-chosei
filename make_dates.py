"""調整さんの「日にち候補」に貼り付ける日付の一覧を作る。

使い方:
    python make_dates.py 2027 1
"""
import calendar
import sys
from datetime import date

WEEKDAYS = "月火水木金土日"


def make_dates(year: int, month: int) -> list[str]:
    last_day = calendar.monthrange(year, month)[1]
    lines = []
    for day in range(1, last_day + 1):
        weekday = WEEKDAYS[date(year, month, day).weekday()]
        lines.append(f"{month}/{day} ({weekday})")
    return lines


if __name__ == "__main__":
    if len(sys.argv) == 3:
        year, month = int(sys.argv[1]), int(sys.argv[2])
    else:
        year = int(input("年を入力してください: "))
        month = int(input("月を入力してください: "))
    print("\n".join(make_dates(year, month)))
