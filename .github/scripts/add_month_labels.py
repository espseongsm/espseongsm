"""Add approximate month labels above the snk contribution grid.

snk draws 53 week columns (x = 2 + 16 * i); the last one is the current week.
It leaves empty space above the grid (the viewBox starts at y = -32).
Python, not Rust: the GitHub runner has it built in, so no compile step is needed.

Usage: python3 add_month_labels.py <svg file> <text color>
"""

import datetime as dt
import sys

COLUMNS = 53
MIN_COLUMNS = 3  # a month needs this many columns for its label to fit


def labels(today: dt.date) -> list[tuple[int, str]]:
    last_sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    starts = [last_sunday - dt.timedelta(weeks=COLUMNS - 1 - i) for i in range(COLUMNS)]
    firsts = [
        i for i in range(COLUMNS) if i == 0 or starts[i].month != starts[i - 1].month
    ]
    out: list[tuple[int, str]] = []
    for j, i in enumerate(firsts):
        end = firsts[j + 1] if j + 1 < len(firsts) else COLUMNS
        if end - i < MIN_COLUMNS:
            continue
        text = starts[i].strftime("%b")
        if starts[i].month == 1:  # the year only on January, so labels do not overlap
            text += f" {starts[i].year}"
        out.append((i, text))
    return out


def main() -> None:
    path, color = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        svg = f.read()
    if "</svg>" not in svg:
        sys.exit(f"{path}: no </svg> tag")
    texts = "".join(
        f'<text x="{2 + 16 * i}" y="-12">{text}</text>'
        for i, text in labels(dt.date.today())
    )
    group = (
        '<g font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" '
        f'font-size="11" fill="{color}">{texts}</g>'
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg.replace("</svg>", group + "</svg>", 1))


if __name__ == "__main__":
    main()
