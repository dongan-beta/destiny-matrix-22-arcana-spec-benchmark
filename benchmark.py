"""Reproduce the v1 chart, validate four recorded columns and enumerate the calendar.

Python 3.9+ standard library. No network calls. All paths are relative to this file.
"""
import argparse
import csv
import io
import json
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
START, END = date(1950, 1, 1), date(2024, 12, 31)
DIAGONALS = {"f": ("s1", "s2"), "g": ("p1", "p2"),
             "y": ("s4", "s3"), "k": ("p3", "p4")}


def digits(n):
    return sum(int(c) for c in str(n))


def reduce22(n):
    if type(n) is not int or n < 1:
        raise ValueError("Expected a positive integer")
    while n > 22:
        n = digits(n)
    return n


def axes(day):
    return reduce22(day.day), day.month, reduce22(digits(day.year))


def core(total):
    """Return the center and the outward, ordered tail."""
    d = reduce22(total)
    e = reduce22(total + d)
    d1 = reduce22(d + e)
    return e, (d1, reduce22(d + d1), d)


def chart(day, reference="e1"):
    if reference not in ("e1", "e"):
        raise ValueError("Use e1 or e")
    a, b, c = axes(day)
    e, (_, _, d) = core(a + b + c)
    p = dict(a=a, b=b, c=c, d=d, e=e,
             f=reduce22(a + b), g=reduce22(b + c),
             y=reduce22(c + d), k=reduce22(d + a))
    for q in "abcd":
        p[q + "1"] = reduce22(p[q] + e)
        p[q + "2"] = reduce22(p[q] + p[q + "1"])
        if q in "ab":
            p[q + "3"] = reduce22(p[q + "1"] + e)
    p["e1"] = reduce22(sum(p[q] for q in "fgyk"))
    p["e2"] = reduce22(e + p["e1"])
    for corner, (inner, outer) in DIAGONALS.items():
        p[inner] = reduce22(p[corner] + p[reference])
        p[outer] = reduce22(p[corner] + p[inner])
    p["x"] = reduce22(p["d1"] + p["c1"])
    p["x1"] = reduce22(p["d1"] + p["x"])
    p["x2"] = reduce22(p["c1"] + p["x"])

    def bisect(i, j, left, right):
        if j - i == 1:
            return
        mid = (i + j) // 2
        value = reduce22(left + right)
        p[f"t{mid:02d}"] = value
        bisect(i, mid, left, value)
        bisect(mid, j, value, right)

    anchors = "afbgcydka"
    for i, (left, right) in enumerate(zip(anchors, anchors[1:])):
        bisect(8 * i, 8 * i + 8, p[left], p[right])
    return p


def require(test, label):
    if not test:
        raise ValueError(label)


def check_observations():
    cases = defaultdict(dict)
    dates = {}
    with (DATA / "observations.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            case, pos = row["case"], row["position"]
            require(pos not in cases[case], f"Duplicate {case} {pos}")
            require(dates.setdefault(case, row["date"]) == row["date"], case)
            cases[case][pos] = row
    require(set(cases) == {f"{i:02d}" for i in range(1, 11)}, "Case IDs")
    require(len(set(dates.values())) == 10, "Expected 10 distinct dates")
    counts = Counter()
    for case, rows in sorted(cases.items()):
        day = date.fromisoformat(dates[case])
        model, alternate = chart(day), chart(day, "e")
        require(len(rows) == 88 and set(rows) == set(model), case)
        for key, row in rows.items():
            where = f"{case}/{key}"
            for site in ("dt", "mc", "md"):
                require(row[site] == str(model[key]), where + "/" + site)
            if key in ("e1", "e2"):
                require(row["tm"] == "MISSING", where + "/missing")
                state = "PARTIAL"
            else:
                require(row["tm"] == str(alternate[key]), where + "/tm")
                state = "ALL4" if row["tm"] == row["dt"] else "DIFF"
            require(state == row["state"], where + "/state")
            counts[state] += 1
    require(counts == {"ALL4": 812, "DIFF": 48, "PARTIAL": 20}, counts)
    return dict(counts)


def code(tail):
    return "-".join(map(str, tail))


def calendar():
    centers, tails = Counter(), Counter()
    first = {}
    domain = defaultdict(list)
    for total in range(3, 57):
        _, tail = core(total)
        domain[tail].append(total)
    day = START
    while day <= END:
        e, tail = core(sum(axes(day)))
        centers[e] += 1
        tails[tail] += 1
        first.setdefault(tail, day.isoformat())
        day += timedelta(days=1)
    n = (END - START).days + 1
    require(n == sum(centers.values()) == sum(tails.values()) == 27394, "Dates")
    require(len(centers) == 16 and len(tails) == 26, "Distinct results")
    require(set(tails) == set(domain), "Tail coverage")
    require(set(centers) == {core(i)[0] for i in range(3, 57)}, "Center coverage")
    return dict(start=START.isoformat(), end=END.isoformat(), days=n,
                centers=[dict(center=x, days=centers[x]) for x in sorted(centers)],
                tails=[dict(tail=code(t), days=tails[t], first_date=first[t],
                            theoretical_sums=domain[t]) for t in sorted(tails)])


def as_csv(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: " ".join(map(str, v)) if isinstance(v, list) else v
                         for k, v in row.items()})
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", help="inspect one Gregorian date, YYYY-MM-DD")
    parser.add_argument("--write", action="store_true", help="regenerate aggregates only")
    opts = parser.parse_args()
    if opts.date is not None:
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", opts.date):
                raise ValueError("Use YYYY-MM-DD")
            day = date.fromisoformat(opts.date)
        except ValueError as err:
            parser.error(str(err))
        base, alt = chart(day), chart(day, "e")
        print(json.dumps(dict(date=opts.date, v1=base,
                              tail=code(tuple(base[q] for q in ("d1", "d2", "d"))),
                              alternate_e_changes={k: v for k, v in alt.items() if base[k] != v}),
                         indent=2))
        return
    counts = check_observations()
    result = calendar()
    files = {"distribution.json": json.dumps(result, indent=2) + "\n",
             "centers.csv": as_csv(result["centers"]), "tails.csv": as_csv(result["tails"])}
    for filename, expected in files.items():
        path = DATA / filename
        if opts.write:
            path.write_bytes(expected.encode("utf-8"))
        require(path.read_text(encoding="utf-8") == expected, f"Drift: {filename}")
    print("880 positions checked", counts)
    print("27394 calendar dates | 16 personal centers | 26 ordered tails")


if __name__ == "__main__":
    main()
