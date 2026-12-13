# ReelShelf Movie Collection Manager
## Skill Lab project report

**Stack:** Python, Streamlit, SQLite  
**Database:** movies.db  
**Snapshot date:** 13 December 2026

## 1. Problem Statement

A large personal film library can be difficult to organize, rate, and review. ReelShelf stores movie names, genres, ratings, and release years in a local SQLite database, then provides a single interface to add, browse, and analyze the collection.

## 2. Features Implemented

- Add a movie selected from catalog suggestions; fill year and genre when metadata is available.
- Allow manual year/genre entry for a selected title if online metadata is unavailable.
- Browse movie cards with title search, genre filter, sort options, and delete controls.
- View the average rating, highest-rated movie or ties, and genre-wise counts and rating summaries.
- Show the five newest movie names in a circular title carousel with no poster dependency.

## 3. Database Design

The app initializes movies.db and a movies table with:

| Column | Type | Rules |
| --- | --- | --- |
| movie_id | INTEGER | Primary key, auto-increment |
| movie_name | TEXT | Required, non-blank |
| genre | TEXT | Required, non-blank |
| rating | REAL | Required, from 0 to 10 |
| release_year | INTEGER | Required, from 1888 to 2100 |

The database uses CHECK constraints for required text and numeric ranges. Inserts, filters, and deletes use parameterized SQL.

## 4. Results Snapshot

The supplied database contains 10 movies across 6 genres. The average personal rating is 8.6/10. The highest-rated movie is The Odyssey at 10.0/10. These values are calculated from current saved rows and change as the collection is edited.

## 5. Testing Performed

- Python syntax compilation passed for app.py, db.py, and movie_lookup.py.
- A temporary SQLite test database verified schema creation, insert/read, rating and genre aggregates, and delete.
- Read-only queries verified the current project database schema and summary values.

## 6. Screenshots

The five required screenshot files have not yet been captured into this workspace. Add genuine screenshots of the running app/database using the filenames listed in screenshots/README.md before submission.

## 7. Learning Outcomes

The project practiced requirements analysis, relational schema design, parameterized SQL, validation, Python virtual environments, Streamlit forms and layouts, and iterative AI-assisted development. It also reinforced that optional metadata or poster assets must not block the core save workflow.

## Prompts Used

See PROMPTS_USED.md for the ordered development prompt record. The report follows the supplied Skill Lab report format in Movie_Collection_Manager_Project_Report.docx.
