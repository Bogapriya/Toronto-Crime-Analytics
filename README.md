# Toronto Crime Analytics

**[Try the live dashboard](https://toronto-crime-analytics-gvjzykagavstgxmho5zm4u.streamlit.app)**

An interactive Streamlit dashboard for exploring Toronto Police Service Major Crime Indicators (about 475,000 incidents from 2014 onward) by time, offence, premise type, neighbourhood and location. It was built by a five-person team using Agile sprints and test-driven development.

![Crime hotspot map](docs/images/Map_Hotspots.png)

## What it does
- **Filters:** date range, offence type, neighbourhood and premise type, all applied together.
- **Charts:** incidents by hour of day, offence, premise type and neighbourhood, plus a daily timeline (Plotly).
- **Hotspot map:** incidents grouped into roughly 1 km grid cells and shown on an interactive Folium map, colour-coded by incident count.
- **Data cleaning:** removes "NSA" (not specified area) placeholder rows and records with 0,0 coordinates before analysis.

![Dashboard](docs/images/Dashboard_full.png)

## How it was built
- **Process:** two sprints, 12 user stories (US-01 to US-12), with a feature branch and pull request for each story. Burndown charts and the activity log are in [`docs/images/`](docs/images/).
- **Test-driven development:** tests were written before the code for each module (see the `RED` → `GREEN` → `REFACTOR` commits). The suite is in [`tests/`](tests/) and runs automatically on every push.
- **Stack:** Python, pandas, Streamlit, Plotly, Folium, pytest, GitHub Actions.

## Business question
Which major offences are most common in Toronto, where do they occur,
and how have they changed over time?

## Key findings (2014–2025)
Based on 456,467 offence records (397,978 unique events) after cleaning.

1. **Assault is the largest category**, at 53% of records, followed by
   Break and Enter (18%) and Auto Theft (17%).
2. **Auto theft fell 41%** from its 2023 peak (12,410 records) to 7,267
   in 2025, though 2025 was still about double 2014 (3,660).
3. **Outside locations (27%) and apartments (24%)** were the most common
   premise types.

**Who could use this:** community safety planners, as a starting point
for deciding which offence types and settings to examine further.

*Source: Toronto Police Service Major Crime Indicators, extract with
occurrences to March 2026. Counts reflect reported crime, by occurrence
year, and are not population-adjusted. Later reports may change recent
years.*

*Counts include 33,247 rows that match another row except for ID.
Removing them changes the auto theft decline from 41% to 43%.*

## Run it locally
```bash
git clone https://github.com/Bogapriya/Toronto-Crime-Analytics.git
cd Toronto-Crime-Analytics
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
1. Download the data as described in [`data/README.md`](data/README.md).
2. Run the tests and start the app:
   ```bash
   pytest -q
   streamlit run src/app.py
   ```

## Project structure
```
├── src/                 # app.py (Streamlit entry point) and analysis modules
├── tests/               # pytest unit tests, one file per module
├── data/                # download instructions (raw CSV is not committed)
├── docs/images/         # screenshots, burndown charts, sprint evidence
├── requirements.txt
└── pytest.ini
```

## Limitations
- **Counts are not rates.** Neighbourhoods are compared by raw incident counts, without adjusting for resident or daytime population, so busy downtown areas rank high partly because more people are there.
- **Reported crime only.** Recorded incidents reflect reporting and policing patterns as well as actual crime.
- **Approximate locations.** The police service offsets incident locations to protect privacy, so hotspots are approximate.

## Team and my role
University of Niagara Falls, Master of Data Analytics coursework (June 2026). Five-person team.

| Member | Main contributions |
|---|---|
| @sulav11ach | Streamlit dashboard, dynamic charts, hotspot map, premise breakdown (US-09 to US-12) |
| @sagorsengupta123-coder | Coordinate cleaning, crimes-by-hour analysis (US-03, US-04) |
| @pritikhadka1656 | Offence distribution (US-05) |
| @Riddhi7086 | Police division workloads (US-08), sprint evidence |
| **@Bogapriya (me)** | Repository setup, data ingestion module with error handling (US-01), and NSA placeholder filter (US-02), both built test-first |

**After the course (solo):** restructured the repository, connected the cleaning modules to the app, added the missing cleaner tests, CI, and documentation.

## Roadmap
- [ ] Per-capita crime rates using City of Toronto neighbourhood population
- [ ] Year-over-year change with confidence intervals
- [ ] SQL (DuckDB) analysis layer
- [ ] Public deployment on Streamlit Community Cloud
