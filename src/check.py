"""Check the published figures against the raw files, without using build.py.

Run:  python src/check.py
"""
import sys

from checklib import expect, finish, headline, opening, read, text


def main():
    """Run every check."""
    head, data = opening()
    per, count = read("EN.GHG.CO2.PC.CE.AR5"), read("SP.POP.TOTL")
    places = data["countries"]
    expect(not set(places) & {"WLD", "SSF", "EUU", "HIC", "AFE"}, "no regional totals are counted as countries")
    real = [c for c in places if 2024 in per.get(c, {}) and 2024 in count.get(c, {})]
    total = {c: {y: per[c][y] * count[c][y] / 1e6 for y in range(1970, 2025)} for c in real}
    since = {c: sum(total[c].values()) for c in real}
    now = {c: total[c][2024] for c in real}

    wrong = points = 0
    for code, place in [*places.items(), *data["regions"].items()]:
        for key, values in place["s"].items():
            for year, value in values:
                true = per[code][int(year)] * (1 if key == "person" else count[code][int(year)] / 1e6)
                points += 1
                wrong += abs(true - value) > (0.00051 if key == "person" else 0.0051)
    expect(not wrong and points > 20000, f"all {points} dashboard points match the raw files")

    off = [c for c in real if abs(data["ranking"][c][0] - count[c][2024]) > 0.5 or abs(data["ranking"][c][1] - per[c][2024]) > 0.00051
           or abs(data["ranking"][c][2] - now[c]) > 0.0051 or abs(data["ranking"][c][3] - since[c]) > 0.051]
    expect(not off and set(real) == set(data["ranking"]), f"all {len(real)} ranked countries match a fresh calculation")

    def share(values, members):
        return 100 * sum(values[c] for c in members) / sum(values.values())
    people = {c: count[c][2024] for c in real}
    for region, shown in data["shares"].items():
        members = [c for c in real if places[c]["region"] == region]
        fresh = [share(v, members) for v in (people, now, since)]
        expect(max(abs(a - b) for a, b in zip(fresh, shown)) < 0.051, f"shares for {data['regions'][region]['name']}: {shown}")
    world = per["WLD"][2024] * count["WLD"][2024] / 1e6
    expect(abs(sum(now.values()) / world - 1) < 0.01, "countries add up to within 1% of the world total")

    africa = [c for c in real if places[c]["region"] == "SSF"]
    kenya, usa, china = (per[c] for c in ("KEN", "USA", "CHN"))
    headline(head, {
        "last": max(kenya), "countries": len(real), "kenya": kenya[2024], "usa": usa[2024], "china": china[2024], "world": per["WLD"][2024],
        "usa_days": 365 * kenya[2024] / usa[2024], "china_days": 365 * kenya[2024] / china[2024], "usa_1970": usa[1970], "china_1970": china[1970],
        "africa_people": share(people, africa), "africa_total": share(now, africa), "africa_since": share(since, africa),
        "china_share": share(now, ["CHN"]), "usa_share": share(now, ["USA"]), "china_since": share(since, ["CHN"]), "usa_since": share(since, ["USA"]),
    }, {"kenya": 0.0051})

    claim = (f"The average person in the United States causes as much carbon dioxide in about {head['usa_days']:.0f} days "
             "as the average person in Kenya does in a whole year.")
    for path in ("dashboard/index.html", "README.md"):
        expect(claim in text(path), f"{path} states the computed finding")
        expect(f"{head['africa_people']}% of the world’s people and causes {head['africa_total']}% of its carbon dioxide" in text(path),
               f"{path} states the computed African shares")
    big = {c for c in real if people[c] >= 1e6}
    expect({"QAT", "BHR", "KWT"} == set(sorted(big, key=lambda c: -per[c][2024])[:3]) and max(now, key=now.get) == "CHN"
           and sorted(since, key=since.get)[-2:] == ["USA", "CHN"], "the page's sentence on the three ways to count holds")
    return finish()


if __name__ == "__main__":
    sys.exit(main())
