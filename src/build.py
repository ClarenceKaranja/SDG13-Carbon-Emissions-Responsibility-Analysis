"""Turn the raw World Bank files into the results tables and the dashboard data.

Run from anywhere:  python src/build.py
"""
import json

import pandas as pd

import worldbank as wb

PER_PERSON, PEOPLE = "EN.GHG.CO2.PC.CE.AR5", "SP.POP.TOTL"
FIRST, LAST = 1970, 2024
SMALLEST = 1_000_000       # people; smaller places are left out of the rankings


def totals(per_person, population):
    """Total emissions in million tonnes: tonnes per person times people."""
    return (per_person * population).loc[:, FIRST:LAST] / 1e6


def ranking(per_person, population, people):
    """Three ways to count: per person now, in total now, and added up since 1970."""
    total = totals(per_person, population).reindex(people.index)
    table = pd.DataFrame({"country": people["name"], "region": people["region"], "people": population[LAST],
                          "per_person": per_person[LAST], "total": total[LAST],
                          "since_1970": total.sum(axis=1, min_count=LAST - FIRST + 1)}).reindex(people.index)
    return table.dropna(subset=["per_person", "people"])


def by_region(table):
    """Each region's share of people beside its share of emissions, now and since 1970."""
    shares = table.groupby("region")[["people", "total", "since_1970"]].sum()
    return (100 * shares / shares.sum()).round(1)


def main():
    """Build everything."""
    per_person, population = wb.load(PER_PERSON), wb.load(PEOPLE)
    people = wb.countries(PER_PERSON)
    table = ranking(per_person, population, people)
    shares = by_region(table)
    now = per_person[LAST]
    head = {
        "last": LAST, "countries": len(table),
        "kenya": round(float(now["KEN"]), 2), "usa": round(float(now["USA"]), 1), "china": round(float(now["CHN"]), 1), "world": round(float(now["WLD"]), 1),
        "usa_days": round(365 * float(now["KEN"] / now["USA"]), 1), "china_days": round(365 * float(now["KEN"] / now["CHN"]), 1),
        "usa_1970": round(float(per_person.loc["USA", FIRST]), 1), "china_1970": round(float(per_person.loc["CHN", FIRST]), 1),
        "africa_people": float(shares.loc["SSF", "people"]), "africa_total": float(shares.loc["SSF", "total"]), "africa_since": float(shares.loc["SSF", "since_1970"]),
        "china_share": round(100 * float(table.loc["CHN", "total"] / table["total"].sum()), 1),
        "usa_share": round(100 * float(table.loc["USA", "total"] / table["total"].sum()), 1),
        "china_since": round(100 * float(table.loc["CHN", "since_1970"] / table["since_1970"].sum()), 1),
        "usa_since": round(100 * float(table.loc["USA", "since_1970"] / table["since_1970"].sum()), 1),
    }

    keep = [*people.index, *wb.REGIONS]
    frames = {"person": per_person.loc[:, FIRST:LAST].round(3), "total": totals(per_person, population).round(2)}
    series = pd.concat(
        [t.loc[t.index.isin(keep)].rename_axis("code").reset_index()
         .melt("code", var_name="year", value_name="value").dropna().assign(measure=key) for key, t in frames.items()])
    series = series.sort_values(["measure", "code", "year"])[["measure", "code", "year", "value"]]

    out = table.round({"per_person": 3, "total": 2, "since_1970": 1}).rename_axis("code").reset_index()
    wb.write_table("measures", series)
    wb.write_table("ranking", out)
    wb.write_table("region_shares", shares.rename_axis("code").reset_index())
    wb.write_json(wb.ROOT / "results" / "headline.json", head)

    nested = {}
    for (code, key), part in series.groupby(["code", "measure"]):
        nested.setdefault(code, {})[key] = part[["year", "value"]].to_numpy().tolist()
    wb.write_dashboard({
        "goal": 13, "head": head, "smallest": SMALLEST,
        "regions": {c: {"name": n, "s": nested[c]} for c, n in wb.REGIONS.items()},
        "countries": {c: {"name": r["name"], "region": r["region"], "s": nested.get(c, {})} for c, r in people.iterrows()},
        "ranking": {r["code"]: [int(r["people"]), r["per_person"], r["total"], r["since_1970"]] for _, r in out.iterrows()},
        "shares": {c: [float(v) for v in r] for c, r in shares.iterrows()},
    })
    print(json.dumps(head, indent=2))
    print(shares)
    return table


if __name__ == "__main__":
    main()
