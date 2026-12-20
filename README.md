# SDG 13: Who is responsible for carbon emissions?

An interactive dashboard that counts carbon dioxide three ways: per person, per country, and added up since 1970. Part of a series with one project for each Sustainable Development Goal.

**Finding.** The average person in the United States causes as much carbon dioxide in about 10 days as the average person in Kenya does in a whole year.

![Two charts. Left: carbon dioxide per person since 1970, falling in the United States, rising in China and almost flat in Kenya. Right: each region's share of the world's people beside its share of emissions.](results/people_and_emissions.png)

## Open the dashboard

Download the project and open `dashboard/index.html` in a browser. It needs no server and no internet connection. You can:

- guess the date when an average American passes an average Kenyan's yearly emissions, then check
- try the same comparison for any two countries
- rank countries per person, in total, or since 1970
- compare each region's share of people with its share of emissions

## Problem

SDG 13 calls for urgent action on climate change. Who should act first depends on how emissions are counted. This project shows the main ways side by side.

## Key findings

- The United States emits 13.6 tonnes per person a year, China 9.3 and Kenya 0.38. The world average is 4.7.
- China emits the most in total: 34.6% of the world's carbon dioxide in 2024, against 12.2% for the United States. Added up since 1970, they are almost level, at 20.7% and 20.0%.
- Sub-Saharan Africa has 15.8% of the world’s people and causes 2.4% of its carbon dioxide.
- Emissions per person in the United States fell from 22.4 tonnes in 1970 to 13.6 in 2024. In China they rose from 1.1 to 9.3.

## Data and ethics

| Series | World Bank code | Original source |
|---|---|---|
| Carbon dioxide per person, tonnes | `EN.GHG.CO2.PC.CE.AR5` | EDGAR, Joint Research Centre of the European Commission |
| Population | `SP.POP.TOTL` | United Nations and national statistical offices |

Licence: CC BY 4.0, as stated in the World Bank's record for each series. Download date, web address and checksum for each file are in [`data/sources.json`](data/sources.json).

The data are national and regional totals, with no personal information. Limits to keep in mind:

- Clearing forest and other land use is not counted. That matters most for countries such as Brazil, Indonesia and the Democratic Republic of the Congo.
- Emissions are counted where they happen, not where the goods are used.
- Only carbon dioxide is included, not methane or other gases.
- Counting from 1970 leaves out earlier emissions, which were mostly from Europe and North America.
- An average hides large differences between people in the same country.

## Methods

1. **Days to match.** 365 times one country's yearly emissions per person, divided by the other's.
2. **Totals.** Emissions per person times population, for each country and year. The countries add up to within 1% of the World Bank's world figure.
3. **Since 1970.** The yearly totals added up from 1970 to 2024.
4. **Shares.** Each region's share of people and of emissions, from the same 203 countries.
5. **No forecast.** Future emissions depend on policy and prices that these data do not hold.

## Reproduce it

Python 3.13.

```
pip install -r requirements.txt
python src/build.py
python src/check.py
```

`build.py` rebuilds every table and the dashboard data from the files in `data/raw`. `check.py` recalculates the published figures with separate code and confirms they match. To refresh the data, run `python src/download_data.py` first; newer files will change the results. [`notebooks/main.ipynb`](notebooks/main.ipynb) walks through the analysis.

## Future improvements

- Add emissions from land use, which would change the picture for forest countries.
- Compare emissions by where goods are made with emissions by where they are used.

Author: Clarence Karanja
