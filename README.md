# Project 18 – Cosine-Similarity Movie Recommender

A Streamlit web application demonstrating user-based collaborative filtering with mean-centred cosine similarity.

## Features
- Built-in starter data so the app runs immediately: 2,000 films across 22 genres and 700 viewers with 56,907 real ratings, taken from the open MovieTweetings dataset (see *Starter data*).
- Import MovieLens Latest Small `ratings.csv` and `movies.csv`.
- SQLite database with Users, Movies, Ratings and Recommendations tables.
- Mean-centred rating vectors, dot product, Euclidean norm and cosine similarity implemented in Python.
- Similarity explorer and comparison with Euclidean-distance-based similarity.
- Weighted rating prediction and top-k recommendations using a heap.
- Holdout evaluation with MAE and RMSE.

## Run on Windows (VS Code / PowerShell)
1. Install Python 3.10 or newer.
2. Extract this ZIP and open the extracted folder in VS Code.
3. Open Terminal in the project folder.
4. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

5. Install dependencies:

```powershell
pip install -r requirements.txt
```

6. Start the website:

```powershell
python -m streamlit run app.py
```

Streamlit will open the website in your browser, usually at `http://localhost:8501`.

## Your own ratings (logged-in members)
Every account is also a *viewer* inside the recommender, so you are compared like any of the 700 starter viewers.
- Log in, open **For You**, and tap stars on the films shown (10 at a time, **Show different films** for more). The same stars on **My List** count too.
- Once you have rated 5 films that other viewers also rated, **Your top picks**, **Viewers like you** and the taste profile appear. Mix high and low ratings: rating everything the same gives no signal.
- **Compare ratings** on a neighbour card opens the **Lab** with *You* against that viewer, film by film. In the Lab you can pick any two viewers, including yourself.
- Ratings are stored in the `account_ratings` table, separate from the dataset, so importing a new dataset never mixes your stars into it (they are cleared on import because film ids can change meaning). Other members appear to you only as "Member N", never by username.
- Old databases are upgraded automatically: existing accounts get a viewer id and stars already given on My List are carried over at the next login.

## Starter data
`data/starter_movies.csv` and `data/starter_ratings.csv.gz` hold 2,000 films and 700 viewers with 56,907 ratings (0.5 to 5 stars). They are a sample of the open **MovieTweetings** dataset (Simon Dooms, MIT licence, https://github.com/sidooms/MovieTweetings), built by `tools/build_starter_data.py`. Run that script with a newer `movies.dat` / `ratings.dat` to rebuild the sample.

The first twelve films keep ids 1-12, so their posters in `assets/posters` still match. Films 13-2000 show a coloured placeholder until you download their posters (see below). A database created by an older version of the app that still holds only the earlier starter films is upgraded automatically on the next start; accounts are kept. Saved films with ids above 12 are removed in that case, because those ids meant different films before.

## High-quality movie posters
Open **Data** in the website, enter a TMDB API Read Access Token, and select **Download high-quality posters**.
TMDB requires a free account and API token; posters are cached locally in `static/tmdb_posters/` and shown with
portrait-safe cropping. The token is used only for the current browser session and is not saved in the project.
This product uses the TMDB API but is not endorsed or certified by TMDB.

## Import MovieLens
Download the Latest Small dataset from https://grouplens.org/datasets/movielens/latest/
Unzip it, then upload `ratings.csv` and `movies.csv` on the Dataset & Database page.

## Project structure
- `app.py`: Streamlit website (pages and wiring)
- `math_engine/`: Linear Algebra and recommendation algorithms
- `db/`: SQLite schema and database operations
- `ds/`: top-k heap implementation
- `utils/`: dataset loading and demo data
- `tests/`: basic automated tests
- `report/`: report outline

## Run tests
```powershell
pytest -q
```

## Important academic note
This is a starter implementation. Review and understand every algorithm, run tests, use the dataset required by your instructor, and adapt the report and presentation to your actual team work. The built-in dataset is a sample of MovieTweetings (real ratings collected from tweets), not MovieLens data.

## Frontend (HiAnime-style theme)
- Deep indigo `#201f31` background with a soft pink `#ffbade` accent, Poppins type.
- Header with a global search bar (searching jumps to Movies) and pill navigation.
- Spotlight banner with working ‹ › arrows to cycle the top 5 most-rated films.
- Poster cards with pastel badges (rating, rated-by count, genre), rank pills, a play overlay on hover and the title underneath.
- Home has a main column (Trending, Top rated, Newest) and a sidebar with clickable colour-coded genres and a ranked "Top rated" list.
- Recommendations show a lime "NN% Match" badge and how many similar viewers backed them.
- Spotlight auto-advances every 6 seconds (`SPOT_SECONDS` in `app.py`); the ‹ › arrows restart the timer.
- Login / Sign up with accounts stored in the same SQLite database (`db/auth.py`, salted PBKDF2 hashes). A logged-in viewer's My List is saved to their account.
- Theme tokens live in `.streamlit/config.toml` (native widgets) and `ui/theme.py` (change colours in the `:root` block).

### Frontend files
- `ui/theme.py`: the stylesheet (change colours in the `:root` block at the top)
- `ui/components.py`: HTML builders for posters, tiles, gauge, histogram
- `utils/catalog.py`: catalogue statistics used by the interface

If you used an earlier version, delete `data/recommender.db` once so the corrected demo data is loaded.
