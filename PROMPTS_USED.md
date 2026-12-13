# Prompts Used During Development

This record preserves the prompts that guided the assessment build. The initial user brief supplied the complete business scenario, mandatory stack, fields, features, workflow, documentation, and screenshot requirements; the prompts below capture the build and refinement requests used in this session.

## Prompt 1 — Requirements and solution plan

> Build a proper working prototype for the Movie Collection Manager skill lab project. Follow the supplied requirements: Python, Streamlit, SQLite, virtual environment, a `movies.db` database, and a `movies` table with movie ID, name, genre, rating, and release year. Implement add movie, view movies, average rating, highest rated movie, and genre-wise summary. Include requirement analysis, database design, application, testing, and documentation.

## Prompt 2 — Database design

> Design a small SQLite data layer for the movie collection. Create the database and required table on first run, validate required movie names and genres, constrain ratings to 0–10 and years to a valid range, and provide safe insert, browse/filter, average/highest-rating, genre summary, and delete operations.

## Prompt 3 — Application generation

> Create a clean Streamlit Movie Collection Manager with an overview, add movie form, searchable/filterable/sortable collection table, and insights page. Use the SQLite layer for all stored data. Show useful empty states, validation, success feedback, average rating, highest-rated movie, genre summary, and a genre chart.

## Prompt 4 — Improvement and submission readiness

> Avoid glassmorphism. Use a polished, readable, restrained visual style. Make the project easy to run in a Python virtual environment, and prepare a README, project report, prompt record, testing notes, and screenshot evidence for the required workflows.

## Prompt 5 — Cinejoy-inspired poster shelf

> Take inspiration from Cinejoy's movie discovery page. Revert the generated poster wall and create a poster-led landing page that uses real movie posters, arranged in a horizontal shelf with subtle entrance and hover animations. Keep movie titles, genre, year, and rating readable, and provide a genre-colored fallback for titles without a mapped poster.

## Prompt 6 — Verified title autocomplete

> Add movie-name suggestions as the user types. Show matching real film titles with release years, allow choosing a suggestion with one click, fill the selected title and year, and keep saving disabled until a catalog result is selected so arbitrary names cannot be added.

## Prompt 7 — Automatic genre and year

> When a catalog movie is selected, fetch its metadata and automatically fill the release year and genre. Keep those fields locked to the selected movie, and keep saving disabled if its metadata cannot be loaded.

## Prompt 8 — Poster coverage and shelf size

> Fix blank movie posters, including The Odyssey and Avengers Endgame. Resolve poster artwork for newly selected catalog titles where available and limit the Recently added poster shelf to the five newest movies.

## Prompt 9 — Persist selected posters

> Every movie added through the app should retain the poster chosen from its catalog result. Store the poster URL with the movie, use that stored artwork on the landing-page shelf, and prevent saving a newly selected title if no poster is available.

## Prompt 10 — Remove poster dependency and animate recent titles

> Scrap poster support entirely so an unavailable poster can never block adding a movie. Remove poster lookups, storage, previews, and poster-based save restrictions. Replace the recent-movies display with a looping animated strip of rectangular, title-only cards, showing the five newest movies. Keep catalog title selection and automatic year/genre fill when available, and allow saving a selected movie if metadata lookup is unavailable.

## Prompt 11 — Modern Browse and Insights pages

> Redesign Browse collection and Insights to feel modern, polished, and visually engaging instead of looking like old spreadsheet tables. Keep filtering, sorting, deletion, and all collection statistics, but present movies as responsive cards with rating visuals, genre summaries as proportional visual cards, and highly rated movies as featured picks.

## Prompt 12 — Exciting landing page

> Beautify the landing page so it feels exciting when users arrive. Create a cinematic, energetic hero, surface a top-rated movie, add clear Add/Browse actions, make collection stats more prominent, and give the recent-title strip more room. Keep the interface image-free and avoid glass effects.

## Prompt 13 — Fix clipped page headers

> Fix the section headers shown clipped on Add a movie, Browse collection, and Insights. Give the shared eyebrow label more reliable line height and spacing, and render each eyebrow, title, and description together as one header block.

## Prompt 14 — React Bits circular carousel

> Replace the flat recent-title ticker with a circular 3D carousel inspired by React Bits Circular Carousel. Keep movie cards title-only with no posters, and support momentum drag, snapping, wheel movement, arrow controls, pause on hover, and click-to-focus.

## Original brief

The full requirements were supplied in the project request in this chat. They specify a personal collection across movie genres and require evidence for database creation, successful record addition, collection browsing, summary calculations, and genre/category summary.

## Prompt 15 — Project report preparation

> Prepare the project report using the documentation and screenshot requirements from the original Movie Collection Manager brief, the later submission announcement, and the attached Skill Lab report format. Include the required report sections, testing, database design, features, screenshots, prompts used, and learning outcomes; preserve the supplied template.
