# ReelShelf — Movie Collection Manager

A local Streamlit application for cataloguing movies, recording personal ratings, and reviewing collection statistics. Data is stored in `movies.db` using SQLite.

## Requirements

- Python 3.10 or newer
- Windows PowerShell (commands below) or a terminal with Python and `venv`

## Set up and run

From this project folder, run (internet access is needed for the first dependency install):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, run the app with the virtual environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit opens the app at `http://localhost:8501`. On first launch, `db.py` creates `movies.db` and the `movies` table beside the application. Keep the app running while using the browser tab. Stop it with **Ctrl+C** in the terminal.

This assessment workspace already includes a `.venv` configured to use the Python packages preinstalled on this machine, because package downloads are blocked here. To run that prepared environment without reinstalling dependencies:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Features

- **Overview:** a cinematic hero highlighting your top-rated movie, quick Add/Browse actions, collection metrics, and an interactive 3D circular carousel of the five newest titles. Drag, scroll, click, or use its arrows to move around the ring.
- **Add a movie:** type a title and choose a matching IMDb result. The selected film's release year and genre are filled from its metadata when available. A selected title can still be added if metadata is unavailable; fill in its year and genre manually.
- **Browse collection:** searchable, filterable, sortable movie cards with rating bars; records can also be removed.
- **Insights:** rating and collection metrics, visual genre cards with relative collection bars, and highlighted top-rated films.
- **SQLite storage:** records persist between runs in `movies.db`.

## Database design

| Column | SQLite type | Rules |
| --- | --- | --- |
| `movie_id` | `INTEGER` | Primary key; auto-increment |
| `movie_name` | `TEXT` | Required and non-blank |
| `genre` | `TEXT` | Required and non-blank |
| `rating` | `REAL` | Required; 0 through 10 |
| `release_year` | `INTEGER` | Required; 1888 through 2100 |

The application uses parameterized SQL for inserts, filters, and deletes. Its overview and insights are calculated from stored records rather than hard-coded values.

## Project files

- `app.py` — Streamlit interface and page flow
- `db.py` — SQLite setup, inserts, queries, and deletion
- `movie_lookup.py` — title suggestions and selected-title metadata lookup
- `movies.db` — application data, generated on first run
- `PROJECT_REPORT.md` — submission report
- `PROMPTS_USED.md` — development prompt record
- `screenshots/` — screenshot evidence

## Evidence and report

See [PROJECT_REPORT.md](PROJECT_REPORT.md) for the problem statement, implementation notes, testing record, learning outcomes, and screenshot checklist. Capture the five required screenshots into `screenshots/` by following `screenshots/README.md`.

The landing page places the five most recent movie names in a 3D circular carousel inspired by [React Bits' Circular Carousel](https://reactbits.dev/components/circular-carousel). Cards can be dragged, scrolled, clicked to focus, and moved with arrow controls. The carousel is rendered locally in Streamlit and uses no external images or poster data.

Title search and automatic metadata lookup need an internet connection. The app uses IMDb's suggestion endpoint to find verified title matches and Cinemeta metadata by IMDb ID to fill the release year and genre. If those details are unavailable, a selected title can still be saved with a manually entered year and genre. These endpoints need no API key, but are undocumented and may change. See the [IMDb endpoint notes](https://github.com/LeMetadatarr/pyimdb/blob/dev/docs/reverse-engineering.md) and [Cinemeta API notes](https://bytetools.bytevancer.com/public-apis/video/cinemeta-api).

## Submission files

- Movie_Collection_Manager_Project_Report.docx — report prepared using the supplied Skill Lab format
- PROJECT_REPORT.md — concise Markdown report
- PROMPTS_USED.md — development prompts in chronological order
- screenshots/ — required evidence folder; capture and add the five listed screenshots before submission
