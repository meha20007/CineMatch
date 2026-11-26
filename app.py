import inspect
import time
from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st

from db import auth
from db.database import init_db, save_dataset, load_dataset, save_recommendations
from math_engine.recommender import MovieRecommender
from math_engine.metrics import evaluate_holdout
from utils.data import load_movielens_uploads, demo_data
from utils.catalog import build_catalog, trending, top_rated, genre_options, favourite_genres, genre_counts
from utils.posters import download_tmdb_posters, TMDBPosterError
from ui.theme import get_css, tile_css
from ui import components as ui

st.set_page_config(page_title="CineMatch | Discover Movies", page_icon="🎬",
                   layout="wide", initial_sidebar_state="collapsed")
st.markdown(get_css(), unsafe_allow_html=True)


# Streamlit renamed use_container_width -> width="stretch"; support both.
def _stretch(fn):
    return {"width": "stretch"} if "width" in inspect.signature(fn).parameters else {"use_container_width": True}


# Viewers need this many films in common before their similarity counts (see MovieRecommender).
MIN_COMMON = 5
BTN = _stretch(st.button)
DL = _stretch(st.download_button)
DF = _stretch(st.dataframe)

# ------------------------------------------------------------------ state
DB_PATH = Path(__file__).resolve().parent / "data" / "recommender.db"
init_db(DB_PATH)
auth.init_auth(DB_PATH)


@st.cache_data
def get_demo():
    return demo_data()


def account_ratings_frame(movies):
    """Ratings that logged-in members gave themselves, as extra 'viewers' (ids >= 1,000,000)."""
    frame = pd.DataFrame(auth.load_all_account_ratings(DB_PATH), columns=["user_id", "movie_id", "rating"])
    return frame[frame.movie_id.isin(movies.movie_id)]


def load_into_state(users, movies, base_ratings):
    """Store the dataset plus every member's own ratings, and everything derived from them.

    base_ratings is the dataset on its own (what is saved in the ratings table); st.session_state.ratings
    adds the accounts' ratings on top, so the engine and every page can treat a member like any viewer.
    """
    extra = account_ratings_frame(movies)
    ratings = pd.concat([base_ratings, extra], ignore_index=True) if not extra.empty else base_ratings
    st.session_state.users = users
    st.session_state.movies = movies
    st.session_state.base_ratings = base_ratings
    st.session_state.ratings = ratings
    st.session_state.engine = MovieRecommender(ratings, movies, min_common=MIN_COMMON)
    st.session_state.catalog = build_catalog(movies, ratings)


def is_old_starter(movies):
    """True for a database that still holds an earlier built-in starter set (nothing imported)."""
    ids = set(movies.movie_id)
    return "Interstellar (2014)" in set(movies.title) and ids in (set(range(1, 13)), set(range(1, 141)))


if "engine" not in st.session_state or "base_ratings" not in st.session_state:
    u, m, r = load_dataset(DB_PATH)
    if r.empty:
        u, m, r = get_demo()
        save_dataset(DB_PATH, u, m, r)
    elif is_old_starter(m):
        # Upgrade to the 2,000-film starter catalogue. Films 1-12 keep their ids; saved films with
        # higher ids belonged to an older starter set and would now mean different films, so they go.
        had_extra = len(m) > 12
        u, m, r = get_demo()
        save_dataset(DB_PATH, u, m, r)
        if had_extra:
            auth.keep_only_saved(DB_PATH, range(1, 13))
    load_into_state(u, m, r)

for key, default in {"watchlist": [], "last_recs": pd.DataFrame(), "last_uid": None,
                     "eval": None, "browse_limit": 24, "page": "Home", "spot_i": 0,
                     "spot_t": time.time(), "user": None, "my_vid": None, "rate_offset": 0, "list_meta": {}, "ml_tab": "all",
                     "ml_sort": "Date added", "fy_key": None}.items():
    st.session_state.setdefault(key, default)

users = st.session_state.users
movies = st.session_state.movies
ratings = st.session_state.ratings
engine = st.session_state.engine
catalog = st.session_state.catalog

# ------------------------------------------------------------- callbacks
PAGES = {"Home": "Home", "Browse": "Movies", "Series": "Series", "TV Shows": "TV Shows",
         "For You": "For You", "My List": "My List", "Similarity Lab": "Lab",
         "Model Evaluation": "Evaluation", "Data & Database": "Data"}


def go(page):
    st.session_state.page = page


SPOT_SECONDS = 6          # spotlight auto-advances every few seconds


def add_to_list(movie_id, title):
    if movie_id not in st.session_state.watchlist:
        st.session_state.watchlist.append(movie_id)
        if st.session_state.user:
            auth.add_watch(DB_PATH, st.session_state.user, movie_id)
        st.toast(f"Added “{title}” to My List", icon="✅")


def remove_from_list(movie_id):
    if movie_id in st.session_state.watchlist:
        st.session_state.watchlist.remove(movie_id)
        st.session_state.list_meta.pop(movie_id, None)
        if st.session_state.user:
            auth.remove_watch(DB_PATH, st.session_state.user, movie_id)
            auth.delete_meta(DB_PATH, st.session_state.user, movie_id)


def meta_of(movie_id):
    """Status / rating / pinned flag of a saved film (new films start as 'want to watch')."""
    return st.session_state.list_meta.setdefault(int(movie_id), {"status": "want", "rating": None, "pinned": False})


def persist_meta(movie_id):
    if st.session_state.user:
        m = meta_of(movie_id)
        auth.save_meta(DB_PATH, st.session_state.user, movie_id, m["status"], m["rating"], m["pinned"])


def set_status(movie_id, status):
    m = meta_of(movie_id)
    m["status"] = status
    if status == "watched":
        m["pinned"] = False
    persist_meta(movie_id)


def toggle_pin(movie_id):
    """Only one film can be 'Up next' at a time."""
    was = meta_of(movie_id)["pinned"]
    for mid, m in st.session_state.list_meta.items():
        if m["pinned"]:
            m["pinned"] = False
            persist_meta(mid)
    meta_of(movie_id)["pinned"] = not was
    persist_meta(movie_id)


def rate_list(movie_id, key):
    value = st.session_state.get(key)
    if value is not None:
        meta_of(movie_id)["rating"] = int(value) + 1
        persist_meta(movie_id)
        if st.session_state.user:                       # a logged-in member's stars also feed the recommender
            save_my_rating(movie_id, int(value) + 1, quiet=True)


def set_tab(tab):
    st.session_state.ml_tab = tab


def rate_film(user_id, movie_id, key):
    """Quick-rate on For You: add the rating, rebuild the engine and refresh the picks."""
    value = st.session_state.get(key)
    if value is None:
        return
    if user_id >= auth.ACCOUNT_VIEWER_BASE:             # a member rating as themselves
        if st.session_state.user and user_id == st.session_state.my_vid:
            save_my_rating(movie_id, float(value) + 1)
        return
    r = st.session_state.base_ratings
    r = r[~((r.user_id == user_id) & (r.movie_id == movie_id))]
    r = pd.concat([r, pd.DataFrame([{"user_id": user_id, "movie_id": movie_id, "rating": float(value) + 1}])],
                  ignore_index=True)
    load_into_state(st.session_state.users, st.session_state.movies, r)
    save_dataset(DB_PATH, st.session_state.users, st.session_state.movies, r)
    st.session_state.fy_key = None
    st.toast("Rating saved. Your picks were refreshed.", icon="⭐")


def save_my_rating(movie_id, rating, quiet=False):
    """Store the logged-in member's rating and rebuild the engine so picks and comparisons update."""
    auth.save_account_rating(DB_PATH, st.session_state.user, movie_id, rating)
    load_into_state(st.session_state.users, st.session_state.movies, st.session_state.base_ratings)
    st.session_state.fy_key = None
    if not quiet:
        st.toast("Rating saved. Your picks were refreshed.", icon="⭐")


def remove_my_rating():
    movie_id = st.session_state.get("rm_rating_pick")
    if movie_id is None or not st.session_state.user:
        return
    auth.delete_account_rating(DB_PATH, st.session_state.user, movie_id)
    meta = st.session_state.list_meta.get(int(movie_id))
    if meta and meta["rating"]:
        meta["rating"] = None
        persist_meta(int(movie_id))
    load_into_state(st.session_state.users, st.session_state.movies, st.session_state.base_ratings)
    st.session_state.fy_key = None
    st.toast("Rating removed.", icon="🗑️")


def viewer_label(v):
    """'You' for the logged-in member, 'Member N' for other members, 'Viewer N' for dataset viewers."""
    v = int(v)
    if st.session_state.my_vid is not None and v == st.session_state.my_vid:
        return "You"
    if v >= auth.ACCOUNT_VIEWER_BASE:
        return f"Member {v - auth.ACCOUNT_VIEWER_BASE}"
    return f"Viewer {v}"


def viewer_options():
    """Everyone who can be picked: the logged-in member first, then dataset viewers and other members."""
    ids = {int(v) for v in st.session_state.users.user_id} | {int(v) for v in st.session_state.ratings.user_id.unique()}
    me = st.session_state.my_vid
    ids.discard(me)
    return ([me] if me is not None else []) + sorted(ids)


def compare_with(a_, b_):
    """'Compare ratings' button on a neighbour card: open the Lab with both viewers chosen."""
    st.session_state.lab_u1, st.session_state.lab_u2 = int(a_), int(b_)
    st.session_state.page = "Similarity Lab"


def more_films():
    st.session_state.rate_offset += 10


def sign_in(username):
    """Log in and merge anything saved before logging in into the account's My List."""
    saved = auth.load_watchlist(DB_PATH, username)
    for mid in st.session_state.watchlist:
        if mid not in saved:
            auth.add_watch(DB_PATH, username, mid)
            saved.append(mid)
    st.session_state.user = username
    st.session_state.watchlist = saved
    st.session_state.list_meta = auth.load_meta(DB_PATH, username)
    st.session_state.my_vid = auth.viewer_id(DB_PATH, username)
    # Stars already given on My List count as ratings too.
    mine = auth.load_account_ratings(DB_PATH, username)
    synced = False
    for mid, meta in st.session_state.list_meta.items():
        if meta.get("rating") and mid not in mine:
            auth.save_account_rating(DB_PATH, username, mid, meta["rating"])
            synced = True
    if synced:
        load_into_state(st.session_state.users, st.session_state.movies, st.session_state.base_ratings)
    for k in ("fy_viewer", "lab_u1", "lab_u2", "cmp_viewer"):
        st.session_state.pop(k, None)
    st.session_state.fy_key = None
    st.session_state.page = "Home"
    st.session_state.flash = f"Welcome, {username}!"


def logout():
    st.session_state.user = None
    st.session_state.watchlist = []
    st.session_state.list_meta = {}
    st.session_state.my_vid = None
    for k in ("fy_viewer", "lab_u1", "lab_u2", "cmp_viewer"):
        st.session_state.pop(k, None)
    st.session_state.fy_key = None
    st.session_state.page = "Home"
    st.session_state.flash = "You have been logged out."


def reset_browse_limit():
    st.session_state.browse_limit = 24


def load_more():
    st.session_state.browse_limit += 24


def do_search():
    """Header search: jump to the Movies page, which filters by the search text."""
    st.session_state.page = "Browse"
    st.session_state.browse_limit = 24


SORT_OPTIONS = ["Most popular", "Highest rated", "Newest", "Title A–Z", "Title Z–A"]
TILES_COLLAPSED = 16


def toggle_genre(genre):
    """Click a tile to filter by it; click the selected tile again to clear."""
    st.session_state.browse_genre = "All genres" if st.session_state.get("browse_genre") == genre else genre
    st.session_state.browse_limit = 24


def set_sort(option):
    st.session_state.browse_sort = option
    st.session_state.browse_limit = 24


def toggle_all_genres():
    st.session_state.show_all_genres = not st.session_state.get("show_all_genres", False)


def see_all_genres():
    st.session_state.browse_genre = "All genres"
    st.session_state.global_search = ""
    st.session_state.show_all_genres = True
    st.session_state.browse_limit = 24
    st.session_state.page = "Browse"


def pick_genre(genre):
    st.session_state.browse_genre = genre
    st.session_state.global_search = ""
    st.session_state.browse_limit = 24
    st.session_state.page = "Browse"


def step_spot(delta):
    st.session_state.spot_i += delta
    st.session_state.spot_t = time.time()      # restart the auto-advance timer


def nav_label(page):
    label = PAGES[page]
    count = len(st.session_state.watchlist)
    return f"{label} · {count}" if page == "My List" and count else label


# ------------------------------------------------------------ navigation
with st.container(key="nav"):
    brand_col, search_col, acct_a, acct_b = st.columns([1.1, 4.3, 0.3, 0.3], vertical_alignment="center")
    brand_col.markdown(ui.brand_html(), unsafe_allow_html=True)
    with search_col:
        st.text_input("Search", key="global_search", placeholder="Search movies or genres…",
                      label_visibility="collapsed", on_change=do_search)
    if st.session_state.user:
        acct_a.button(st.session_state.user[:1].upper(), key="acct_user", on_click=go, args=("My List",),
                      help=f"Logged in as {st.session_state.user}", **BTN)
        acct_b.button("Logout", key="acct_logout", on_click=logout, help="Log out", icon=":material/logout:", **BTN)
    else:
        acct_a.button("Sign up", key="acct_signup", on_click=go, args=("Login",), help="Sign up",
                      icon=":material/person_add:", **BTN)
        acct_b.button("Login", key="acct_login", type="primary", on_click=go, args=("Login",), help="Log in",
                      icon=":material/person:", **BTN)
    with st.container(key="navtabs"):
        for i, (tab, name) in enumerate(zip(st.columns(len(PAGES)), PAGES)):
            tab.button(nav_label(name), key=f"nav_{i}", on_click=go, args=(name,), **BTN,
                       type="primary" if st.session_state.page == name else "secondary")
page = st.session_state.page
if st.session_state.get("flash"):
    st.toast(st.session_state.pop("flash"), icon="✅")


# --------------------------------------------------------------- helpers
def render_poster(row, key, rating=None, rank=None, removable=False, match=False):
    mid = int(row["movie_id"])
    extra = None
    if "supporting_users" in row.index and pd.notna(row["supporting_users"]):
        extra = f"{int(row['supporting_users'])} similar"
    elif "rating_count" in row.index and pd.notna(row["rating_count"]) and int(row["rating_count"]) > 0:
        extra = f"{int(row['rating_count'])} rated"
    note = row.get("why") if "why" in row.index and pd.notna(row.get("why")) else None
    st.markdown(ui.poster_html(row.get("title"), row.get("genres"), mid, rating, rank, match, extra, note),
                unsafe_allow_html=True)
    if removable:
        st.button("Remove", key=f"rm_{key}_{mid}", on_click=remove_from_list, args=(mid,), **BTN)
    else:
        saved = mid in st.session_state.watchlist
        st.button("✓ In My List" if saved else "＋ My List", key=f"add_{key}_{mid}",
                  on_click=add_to_list, args=(mid, str(row.get("title"))), disabled=saved, **BTN)


def poster_grid(frame, key, per_row=4, rating_col=None, show_rank=False, removable=False, match=False):
    frame = frame.reset_index(drop=True)
    for start in range(0, len(frame), per_row):
        row = frame.iloc[start:start + per_row]
        cols = st.columns(per_row)
        first_col = 0
        for offset, (_, movie) in enumerate(row.iterrows()):
            index = start + offset
            with cols[first_col + offset]:
                rating = movie.get(rating_col) if rating_col else None
                render_poster(movie, f"{key}{index}", rating,
                              rank=index + 1 if show_rank else None, removable=removable, match=match)


def section(title, sub=""):
    st.markdown(ui.section_title(title, sub), unsafe_allow_html=True)


def tile_row(items):
    for col, (value, label, glyph) in zip(st.columns(len(items)), items):
        col.markdown(ui.stat_tile(value, label, glyph), unsafe_allow_html=True)


# ------------------------------------------------------------------ HOME
@st.fragment(run_every=SPOT_SECONDS)
def spotlight_banner():
    """Only this block reruns on the timer, so the rest of the page never flickers."""
    spotlight = trending(st.session_state.catalog, 5).reset_index(drop=True)
    if spotlight.empty:
        return
    if time.time() - st.session_state.spot_t >= SPOT_SECONDS - 0.5:
        st.session_state.spot_i += 1
        st.session_state.spot_t = time.time()
    idx = st.session_state.spot_i % len(spotlight)
    s = spotlight.iloc[idx]
    with st.container(key="hero"):
        st.markdown(ui.spotlight_html(idx + 1, s["title"], s["genres"], int(s["movie_id"]),
                                      s["avg_rating"], s["rating_count"], total=len(spotlight)),
                    unsafe_allow_html=True)
        b1, b2, _, a1, a2 = st.columns([1.35, 1.15, 3.75, 0.35, 0.35])
        if b1.button("▶  Get my picks", key="hero_foryou", type="primary", **BTN):
            go("For You")
            st.rerun()                      # full-page rerun to change page
        if b2.button("＋  My List", key="hero_list", **BTN):
            add_to_list(int(s["movie_id"]), str(s["title"]))
            st.rerun()
        a1.button("‹", key="spot_prev", on_click=step_spot, args=(-1,), **BTN)
        a2.button("›", key="spot_next", on_click=step_spot, args=(1,), **BTN)


if page == "Home":
    spotlight_banner()

    st.write("")
    tile_row([(f"{users.user_id.nunique():,}", "Registered viewers", "◉"),
              (f"{movies.movie_id.nunique():,}", "Movies in catalogue", "▣"),
              (f"{len(ratings):,}", "Ratings analysed", "★"),
              (f"{len(st.session_state.watchlist):,}", "Saved to My List", "＋")])

    main_col, side_col = st.columns([3.7, 1.3], gap="large")
    with main_col:
        section("Browse by genre", "Pick a genre to explore")
        gcounts = genre_counts(movies)
        home_genres = sorted(genre_options(movies), key=lambda g: (-gcounts.get(g, 0), g))[:8]
        st.markdown(tile_css(home_genres, gcounts, None, ui.GENRE_PALETTES, ui.FALLBACK_PALETTES, prefix="hg"),
                    unsafe_allow_html=True)
        with st.container(key="home_tiles"):
            for start in range(0, len(home_genres), 4):
                for off, col in enumerate(st.columns(4)):
                    if start + off < len(home_genres):
                        g = home_genres[start + off]
                        col.button(g, key=f"hg_{start + off}", on_click=pick_genre, args=(g,), **BTN)
        st.button(f"See all {len(genre_options(movies))} genres →", key="home_allgen", on_click=see_all_genres)
        section("Trending", "Most rated by viewers")
        poster_grid(trending(catalog, 5), "trend", per_row=4, rating_col="avg_rating", show_rank=True)
        section("Top rated", "Highest average rating")
        poster_grid(top_rated(catalog, 10), "top", per_row=4, rating_col="avg_rating")
        section("Newest releases", "Latest by release year")
        newest = catalog.sort_values("year", ascending=False, na_position="last").head(5)
        poster_grid(newest, "new", per_row=4, rating_col="avg_rating")
    with side_col:
        with st.container(key="side_top"):
            st.markdown(ui.top_list_html(top_rated(catalog, 8), "Top rated"), unsafe_allow_html=True)

    section("How CineMatch thinks", "Collaborative filtering in three steps")
    for col, (n, h, t) in zip(st.columns(3), [
        ("01", "Understand taste", "Each viewer becomes a vector of ratings, centred on their own average."),
        ("02", "Find similar viewers", "Cosine similarity measures how closely two rating patterns point the same way."),
        ("03", "Predict what you'll love", "Similar viewers vote on films you haven't seen; the top scores are ranked with a heap."),
    ]):
        col.markdown(ui.step_card(n, h, t), unsafe_allow_html=True)
    st.caption("The built-in starter data is a 2,000-film sample with real viewer ratings (MovieTweetings). Import MovieLens Latest Small under Data to use a different catalogue.")

# ---------------------------------------------------------------- BROWSE
elif page == "Browse":
    section("Movies", "Use the search bar above, or filter by genre")
    st.session_state.setdefault("browse_genre", "All genres")
    st.session_state.setdefault("browse_sort", "Most popular")
    all_genres = genre_options(movies)
    counts = genre_counts(movies)
    genre = st.session_state.browse_genre
    if genre not in all_genres:
        genre = st.session_state.browse_genre = "All genres"
    expanded = st.session_state.get("show_all_genres", False) or (
        genre in all_genres and all_genres.index(genre) >= TILES_COLLAPSED)
    shown = all_genres if expanded else all_genres[:TILES_COLLAPSED]
    st.markdown(tile_css(shown, counts, genre, ui.GENRE_PALETTES, ui.FALLBACK_PALETTES), unsafe_allow_html=True)
    with st.container(key="tiles"):
        per_row = 8
        for start in range(0, len(shown), per_row):
            for off, col in enumerate(st.columns(per_row)):
                if start + off < len(shown):
                    g = shown[start + off]
                    col.button(g, key=f"gt_{start + off}", on_click=toggle_genre, args=(g,), **BTN)
    if len(all_genres) > TILES_COLLAPSED:
        st.button(f"Show fewer genres ▴" if expanded else f"Show all {len(all_genres)} genres ▾",
                  key="gt_more", on_click=toggle_all_genres, disabled=(
                      genre in all_genres and all_genres.index(genre) >= TILES_COLLAPSED and not
                      st.session_state.get("show_all_genres", False)))
    order = st.session_state.browse_sort
    with st.container(key="sortbar"):
        cols = st.columns([0.75, 1.2, 1.3, 1, 1.1, 1.1, 3])
        cols[0].markdown('<div class="cm-sortlabel">Sort by</div>', unsafe_allow_html=True)
        for i, opt in enumerate(SORT_OPTIONS):
            cols[i + 1].button(opt, key=f"sort_{i}", on_click=set_sort, args=(opt,), **BTN,
                               type="primary" if order == opt else "secondary")

    search = st.session_state.get("global_search", "").strip()
    cat = catalog.copy()
    if search:
        hit = (cat["title"].str.contains(search, case=False, na=False, regex=False)
               | cat["genres"].str.contains(search, case=False, na=False, regex=False))
        cat = cat[hit]
    if genre != "All genres":
        cat = cat[cat["genres"].str.contains(genre, case=False, na=False, regex=False)]
    if order == "Most popular":
        cat = cat.sort_values(["rating_count", "avg_rating"], ascending=False)
    elif order == "Highest rated":
        cat = cat.sort_values(["avg_rating", "rating_count"], ascending=False)
    elif order == "Newest":
        cat = cat.sort_values("year", ascending=False, na_position="last")
    else:
        cat = cat.sort_values("title", key=lambda s: s.astype(str).str.casefold(), ascending=(order == "Title A–Z"))

    limit = st.session_state.browse_limit
    st.caption(f"Showing {min(len(cat), limit):,} of {len(cat):,} films"
               + (f" for “{search}”" if search else ""))
    if cat.empty:
        st.markdown(ui.empty_state("⌕", "No matches", "Try a different search, or clear the genre filter."),
                    unsafe_allow_html=True)
    else:
        poster_grid(cat.head(limit), "browse", rating_col="avg_rating")
        if len(cat) > limit:
            _, mid_col, _ = st.columns([1, 1, 1])
            mid_col.button("Load more films", key="load_more", on_click=load_more, **BTN)

# --------------------------------------------------------------- FOR YOU
elif page == "For You":
    me = st.session_state.my_vid
    st.markdown(ui.page_hero_html("Personalised", "Picked <em>just</em> for you",
                ("Rate films you have seen. CineMatch compares your ratings with every viewer's using "
                 "mean-centred cosine similarity, then predicts what you will like." if me is not None else
                 "Choose a viewer. CineMatch compares their rating pattern with everyone else's "
                 "using mean-centred cosine similarity.")), unsafe_allow_html=True)
    if me is None:
        st.info("You are browsing as a sample viewer. Log in to rate films yourself and get picks built from your own ratings.")
    user_ids = viewer_options()
    with st.container(key="panel"):
        c1, c2, c3 = st.columns([1.2, 1.2, 1], vertical_alignment="bottom")
        uid = int(c1.selectbox("Who is watching?", user_ids, format_func=viewer_label, key="fy_viewer"))
        n = c2.slider("How many picks?", 3, 15, 10)
        refresh = c3.button("↻  Refresh picks", key="find_recs", type="primary", **BTN)

    own = ratings[ratings.user_id == uid]
    genre_of = movies.set_index("movie_id")["genres"].to_dict()
    sims = {}
    nb = engine.compare_user_similarity(uid)
    if not nb.empty:
        sims = dict(zip(nb.other_user.astype(int), nb.cosine_similarity))

    # 1 + 6: taste profile and pick strength
    if own.empty:
        st.info("You have not rated any films yet. Rate a few below to unlock your picks." if uid == me else
                "This viewer has not rated any films yet, so there is nothing to personalise from.")
    else:
        by_genre = {}
        for mid, rate in zip(own.movie_id, own.rating):
            for g in ui.genre_list(genre_of.get(int(mid))):
                by_genre.setdefault(g, []).append(float(rate))
        top = sorted(by_genre.items(), key=lambda kv: (-len(kv[1]), -sum(kv[1]) / len(kv[1])))[:4]
        bars = [(g, int(round(sum(v) / len(v) / 5 * 100))) for g, v in top]
        steps = [(5, "Getting started"), (10, "Fair"), (20, "Good"), (10 ** 9, "Great")]
        label = next(name for limit, name in steps if len(own) < limit)
        pct = {"Getting started": 25, "Fair": 50, "Good": 75, "Great": 100}[label]
        nxt = {"Getting started": (5, "Fair"), "Fair": (10, "Good"), "Good": (20, "Great")}.get(label)
        hint = f"Rate {nxt[0] - len(own)} more films to reach “{nxt[1]}”" if nxt else "Plenty of ratings. Picks are as sharp as they get."
        st.markdown(ui.profile_html(uid, len(own), own.rating.mean(), bars, label, pct, hint,
                                    label=viewer_label(uid)), unsafe_allow_html=True)

    # 3: picks with match % and a "why" line (auto-computed, refreshed on demand)
    key = (uid, n, len(ratings))
    if refresh or st.session_state.fy_key != key:
        with st.spinner("Comparing tastes and predicting ratings…"):
            recs = engine.recommend(uid, n=n)
        if not recs.empty:
            why = []
            for mid in recs.movie_id:
                raters = [(v, r) for v, r in engine.item_users.get(int(mid), {}).items() if sims.get(v, 0) > 0]
                if raters:
                    v, r = max(raters, key=lambda x: sims[x[0]])
                    why.append(f"↳ {viewer_label(v)} ({sims[v] * 100:.0f}% similar) gave it ★{r:g}")
                else:
                    why.append("↳ Predicted from overall taste")
            recs["why"] = why
            save_recommendations(DB_PATH, uid, recs.drop(columns=["why"]))
        st.session_state.last_recs, st.session_state.last_uid, st.session_state.fy_key = recs, uid, key
    recs = st.session_state.last_recs
    if recs.empty:
        if uid == me and len(own) < MIN_COMMON:
            st.warning(f"Rate at least {MIN_COMMON} films below to unlock your picks. "
                       f"Viewers only count as similar once you share {MIN_COMMON} rated films.")
        elif uid == me and own.rating.nunique() == 1:
            st.warning("All your ratings are the same, so CineMatch cannot tell what you like more or less. "
                       "Mix high and low ratings, including films you did not enjoy.")
        else:
            st.warning("Not enough overlapping ratings to recommend movies for this viewer yet.")
    else:
        section("Your top picks" if uid == me else f"Top picks for {viewer_label(uid)}", "Ranked by predicted rating")
        poster_grid(recs, "foryou", per_row=4, rating_col="predicted_rating", show_rank=True, match=True)

    # 4: viewers like you
    close = sorted(((v, s_) for v, s_ in sims.items() if s_ > 0), key=lambda x: -x[1])[:4]
    if close:
        section("Viewers like you", "Their ratings power your picks")
        for slot, col in enumerate(st.columns(4)):
            if slot < len(close):
                v, sim_v = close[slot]
                shared = [m_ for m_ in engine.common_movie_ids(uid, v)
                          if engine.user_items[uid][m_] >= 4 and engine.user_items[v][m_] >= 4][:3]
                loved = []
                for m_ in shared:
                    c1_, c2_ = ui.genre_palette(genre_of.get(m_), m_)
                    loved.append((str(movies.set_index("movie_id").title.get(m_, "")), c1_, c2_))
                col.markdown(ui.neighbour_html(v, sim_v, len(engine.common_movie_ids(uid, v)), loved, slot,
                                               label=viewer_label(v)), unsafe_allow_html=True)
                col.button("Compare ratings", key=f"cmp_{uid}_{v}", on_click=compare_with, args=(uid, v), **BTN)

    # 5: rate films (as yourself when logged in; as the sample viewer when logged out)
    rated_ids = set(own.movie_id.astype(int))
    can_rate = me is None or uid == me
    if can_rate:
        pool = catalog[~catalog.movie_id.isin(rated_ids)].sort_values("rating_count", ascending=False)
        count = 10 if me is not None else 5
        if not pool.empty:
            start = st.session_state.rate_offset % len(pool)
            todo = pool.iloc[start:start + count]
            if len(todo) < count:
                todo = pd.concat([todo, pool.iloc[:count - len(todo)]])
            section("Rate films to build your picks" if me is not None else "Rate more to improve your picks",
                    "Tap the stars on films you have seen")
            for first in range(0, len(todo), 5):
                for col, (_, row) in zip(st.columns(5), todo.iloc[first:first + 5].iterrows()):
                    mid = int(row.movie_id)
                    with col:
                        st.markdown(ui.poster_html(row.title, row.genres, mid), unsafe_allow_html=True)
                        st.feedback("stars", key=f"qr_{uid}_{mid}", on_change=rate_film,
                                    args=(uid, mid, f"qr_{uid}_{mid}"))
            if me is not None:
                st.button("↻  Show different films", key="more_films", on_click=more_films, **BTN)
    else:
        st.caption("You are looking at another viewer. Switch to “You” above to rate films.")

    if not recs.empty:
        with st.expander("See the calculation behind these picks"):
            st.dataframe(recs[["movie_id", "title", "genres", "predicted_rating", "supporting_users"]],
                         hide_index=True, **DF)
        st.download_button("Download recommendations (CSV)", recs.drop(columns=["why"], errors="ignore").to_csv(index=False),
                           f"viewer_{uid}_recommendations.csv", "text/csv", **DL)
    with st.expander("Your ratings" if uid == me else "Viewer's existing ratings"):
        st.dataframe(own.merge(movies, on="movie_id", how="left")[["title", "rating"]]
                     .sort_values("rating", ascending=False), hide_index=True, **DF)
        if uid == me and not own.empty:
            titles = movies.set_index("movie_id")["title"].to_dict()
            st.selectbox("Remove one of your ratings", sorted(rated_ids), key="rm_rating_pick",
                         format_func=lambda m_: titles.get(m_, f"Movie {m_}"))
            st.button("Remove rating", key="rm_rating_btn", on_click=remove_my_rating, **BTN)

# --------------------------------------------------------------- MY LIST
elif page == "My List":
    wl = st.session_state.watchlist
    section("My List", f"{len(wl)} saved")
    if not st.session_state.user:
        st.caption("Log in to keep your list, statuses and ratings across visits.")
    if not wl:
        st.markdown(ui.empty_state("＋", "Your list is empty",
                    "Save films while you browse and they will wait for you here."), unsafe_allow_html=True)
        _, mid_col, _ = st.columns([1, 1, 1])
        mid_col.button("Browse movies", key="empty_browse", type="primary", on_click=go, args=("Browse",), **BTN)
        section("Start with these", "Popular right now")
        poster_grid(trending(catalog, 6), "mlstart", rating_col="avg_rating")
    else:
        saved = catalog[catalog.movie_id.isin(wl)].copy()
        added = {mid: i for i, mid in enumerate(wl)}
        saved["_added"] = saved.movie_id.map(added)
        metas = {int(m_): meta_of(m_) for m_ in saved.movie_id}
        watched_n = sum(1 for v in metas.values() if v["status"] == "watched")
        given = [v["rating"] for v in metas.values() if v["rating"]]
        top_genre = Counter(g for gs in saved.genres for g in ui.genre_list(gs)).most_common(1)
        tile_row([(len(wl), "Films saved", "▣"), (watched_n, "Watched", "✓"),
                  (f"★ {sum(given) / len(given):.1f}" if given else "—", "Average rating you gave", "★"),
                  (top_genre[0][0] if top_genre else "—", "Most saved genre", "◆")])

        # status tabs + sort
        counts = {"all": len(metas), **{k: sum(1 for v in metas.values() if v["status"] == k)
                                        for k in ("want", "watching", "watched")}}
        tabs = [("all", "All"), ("want", "Want to watch"), ("watching", "Watching"), ("watched", "Watched")]
        with st.container(key="mltabs"):
            cols = st.columns([1, 1.5, 1.2, 1.2, 0.4, 1.5], vertical_alignment="center")
            for col, (tab, label) in zip(cols, tabs):
                col.button(f"{label} · {counts[tab]}", key=f"mlt_{tab}", on_click=set_tab, args=(tab,), **BTN,
                           type="primary" if st.session_state.ml_tab == tab else "secondary")
            sort_by = cols[5].selectbox("Sort", ["Date added", "Title A–Z", "Highest rated"], key="ml_sort",
                                        label_visibility="collapsed")

        # up next
        pinned = next((mid for mid, v in metas.items() if v["pinned"] and v["status"] != "watched"), None)
        playing = next((mid for mid, v in metas.items() if v["status"] == "watching"), None)
        spot = pinned or playing
        if spot is not None:
            row = saved[saved.movie_id == spot].iloc[0]
            with st.container(key="upnext"):
                a_, b_, c_ = st.columns([3.2, 1, 0.8], vertical_alignment="center")
                a_.markdown(ui.upnext_html(row.title, row.genres, spot, row.avg_rating, row.rating_count,
                                           metas[spot]["status"]), unsafe_allow_html=True)
                if metas[spot]["status"] == "want":
                    b_.button("▶ Start watching", key="up_start", type="primary", on_click=set_status,
                              args=(spot, "watching"), **BTN)
                else:
                    b_.button("✓ Finished", key="up_done", type="primary", on_click=set_status,
                              args=(spot, "watched"), **BTN)
                c_.button("Unpin" if metas[spot]["pinned"] else "Clear", key="up_unpin",
                          on_click=toggle_pin if metas[spot]["pinned"] else set_status,
                          args=(spot,) if metas[spot]["pinned"] else (spot, "want"), **BTN)

        view = saved if st.session_state.ml_tab == "all" else saved[
            saved.movie_id.map(lambda m_: metas[int(m_)]["status"]) == st.session_state.ml_tab]
        if sort_by == "Title A–Z":
            view = view.sort_values("title")
        elif sort_by == "Highest rated":
            view = view.sort_values("avg_rating", ascending=False)
        else:
            view = view.sort_values("_added", ascending=False)
        if view.empty:
            st.info("Nothing here yet. Use the buttons under a film to move it between tabs.")
        view = view.reset_index(drop=True)
        for start in range(0, len(view), 6):
            for off, col in enumerate(st.columns(6)):
                if start + off >= len(view):
                    continue
                row = view.iloc[start + off]
                mid = int(row.movie_id)
                meta = metas[mid]
                with col:
                    extra = f"{int(row.rating_count)} rated" if pd.notna(row.rating_count) and int(row.rating_count) > 0 else None
                    st.markdown(ui.poster_html(row.title, row.genres, mid, row.avg_rating, None, False, extra,
                                               None, status=meta["status"]), unsafe_allow_html=True)
                    if meta["status"] == "watched":
                        fk = f"mlr_{mid}"
                        if fk not in st.session_state and meta["rating"]:
                            st.session_state[fk] = int(meta["rating"]) - 1
                        st.feedback("stars", key=fk, on_change=rate_list, args=(mid, fk))
                        st.button("✕ Remove", key=f"mlx_{mid}", on_click=remove_from_list, args=(mid,), **BTN)
                    else:
                        x, y, z = st.columns([1.25, 1, 0.6])
                        if meta["status"] == "want":
                            x.button("▶ Start", key=f"mlw_{mid}", on_click=set_status, args=(mid, "watching"), **BTN)
                        else:
                            x.button("✓ Finished", key=f"mlw_{mid}", on_click=set_status, args=(mid, "watched"), **BTN)
                        y.button("Unpin" if meta["pinned"] else "Next", key=f"mlp_{mid}", on_click=toggle_pin,
                                 args=(mid,), **BTN)
                        z.button("✕", key=f"mlx_{mid}", on_click=remove_from_list, args=(mid,), **BTN)

        # because of your list
        weight = Counter(g for gs in saved.genres for g in ui.genre_list(gs))
        pool = catalog[~catalog.movie_id.isin(wl)].copy()
        pool["_score"] = pool.genres.apply(lambda gs: sum(weight.get(g, 0) for g in ui.genre_list(gs)))
        pool = pool[pool._score > 0].sort_values(["_score", "avg_rating"], ascending=False).head(6)
        if not pool.empty:
            section("Because of your list", "Matches the genres you saved most")
            poster_grid(pool, "becauselist", rating_col="avg_rating")

# -------------------------------------------------------- SIMILARITY LAB
elif page == "Similarity Lab":
    st.markdown(ui.page_hero_html("Similarity Lab", "How alike are <em>two</em> viewers?",
                "Ratings are centred on each viewer's own average, then compared on the films both have rated."),
                unsafe_allow_html=True)
    me = st.session_state.my_vid
    user_ids = viewer_options()
    for k in ("lab_u1", "lab_u2"):                      # drop a stale choice (e.g. after logging out)
        if st.session_state.get(k) not in user_ids:
            st.session_state.pop(k, None)
    st.session_state.setdefault("lab_u1", user_ids[0])
    if "lab_u2" not in st.session_state:                # default: your closest match, else the next viewer
        second = user_ids[min(1, len(user_ids) - 1)]
        if me is not None:
            closest = engine.compare_user_similarity(me)
            if not closest.empty and int(closest.iloc[0].other_user) in user_ids:
                second = int(closest.iloc[0].other_user)
        st.session_state.lab_u2 = second
    with st.container(key="panel"):
        a, b = st.columns(2)
        u1 = a.selectbox("First viewer", user_ids, format_func=viewer_label, key="lab_u1")
        u2 = b.selectbox("Second viewer", user_ids, format_func=viewer_label, key="lab_u2")
    if u1 == u2:
        st.warning("Choose two different viewers.")
    else:
        sim, common = engine.cosine_similarity(int(u1), int(u2))
        la, lb = viewer_label(u1), viewer_label(u2)
        st.write("")
        st.markdown(ui.similarity_card(sim, common, la, lb), unsafe_allow_html=True)
        ids = engine.common_movie_ids(int(u1), int(u2))
        if ids:
            va, vb = engine.common_centered_vectors(int(u1), int(u2))
            titles = movies.set_index("movie_id")["title"].to_dict()
            rows = []
            for mid, x, y in list(zip(ids, va, vb))[:30]:
                rows.append({"title": titles.get(mid, f"Movie {mid}"),
                             "a": engine.user_items[int(u1)][mid], "b": engine.user_items[int(u2)][mid],
                             "agree": True if x * y > 0 else (False if x * y < 0 else None)})
            section("Films you both rated", f"{len(ids)} in common" + (" · showing 30" if len(ids) > 30 else ""))
            st.markdown(ui.compare_rows_html(rows, la, lb), unsafe_allow_html=True)
        else:
            st.info("These viewers have no commonly rated movies.")

# ------------------------------------------------------- MODEL EVALUATION
elif page == "Model Evaluation":
    st.markdown(ui.page_hero_html("Model evaluation", "How accurate is <em>CineMatch</em>?",
                "A slice of known ratings is hidden. The model predicts them, and we measure how far off it was."),
                unsafe_allow_html=True)
    with st.container(key="panel"):
        c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
        fraction = c1.slider("Share of ratings to hide", 0.1, 0.4, 0.2, 0.05)
        if c2.button("Run evaluation", key="run_eval", type="primary", **BTN):
            with st.spinner("Hiding ratings and predicting them…"):
                st.session_state.eval = evaluate_holdout(st.session_state.base_ratings, movies, test_fraction=fraction, min_common=MIN_COMMON)

    result = st.session_state.eval
    if result is not None:
        if result["count"] == 0:
            st.warning("Not enough ratings for evaluation.")
        else:
            st.write("")
            tile_row([(f"{result['mae']:.3f}", "MAE · mean absolute error", "Δ"),
                      (f"{result['rmse']:.3f}", "RMSE · penalises big misses", "√"),
                      (f"{result['count']:,}", "Predictions tested", "#")])
            st.caption(f"On a 5-star scale, predictions miss by about {result['mae']:.2f} stars on average.")
            details = result["details"]
            labels = ["0–0.5", "0.5–1", "1–1.5", "1.5–2", "2+"]
            bins = pd.cut(details["absolute_error"], [-0.001, 0.5, 1, 1.5, 2, 99], labels=labels)
            counts = [int((bins == lab).sum()) for lab in labels]
            section("Error distribution", "How many predictions missed by this many stars")
            st.markdown(ui.histogram_html(labels, counts), unsafe_allow_html=True)
            shown = details.merge(movies[["movie_id", "title"]], on="movie_id", how="left").head(30)
            with st.expander("Sample of tested predictions"):
                st.dataframe(shown[["user_id", "title", "actual", "predicted", "absolute_error"]].round(3),
                             hide_index=True, **DF)
            st.download_button("Download evaluation (CSV)", details.to_csv(index=False),
                               "evaluation.csv", "text/csv", **DL)

    section("Cosine similarity vs distance", "Compare one viewer with everyone else")
    who = st.selectbox("Viewer", viewer_options(), key="cmp_viewer", format_func=viewer_label)
    comp = engine.compare_user_similarity(int(who))
    if comp.empty:
        st.info("This viewer shares no rated movies with anyone else.")
    else:
        st.dataframe(comp, hide_index=True, column_config={
            "cosine_similarity": st.column_config.ProgressColumn("Cosine similarity", min_value=-1, max_value=1, format="%.3f"),
            "distance_based_similarity": st.column_config.ProgressColumn("Distance similarity", min_value=0, max_value=1, format="%.3f"),
            "euclidean_distance": st.column_config.NumberColumn("Euclidean distance", format="%.3f"),
        }, **DF)

# ------------------------------------------------------------------ DATA
elif page == "Data & Database":
    section("Dataset & database", "Bring your own MovieLens data")
    density = len(ratings) / max(1, users.user_id.nunique() * movies.movie_id.nunique())
    tile_row([(f"{users.user_id.nunique():,}", "Viewers", "◉"), (f"{movies.movie_id.nunique():,}", "Movies", "▣"),
              (f"{len(ratings):,}", "Ratings", "★"), (f"{density:.1%}", "Matrix filled", "▦")])
    st.write("")
    st.markdown("Download **MovieLens Latest Small** from [GroupLens](https://grouplens.org/datasets/movielens/latest/), "
                "then upload `ratings.csv` and `movies.csv`. Until then the app uses the built-in 2,000-film starter set.")
    section("High-quality posters", "Download correctly matched TMDB artwork for this catalogue")
    st.markdown("Create a free TMDB account, then copy your **API Read Access Token** from "
                "[TMDB API settings](https://www.themoviedb.org/settings/api). The token stays in this browser session "
                "and is not saved in the project.")
    st.caption("This product uses the TMDB API but is not endorsed or certified by TMDB.")
    tmdb_token = st.text_input("TMDB API Read Access Token", type="password", key="tmdb_access_token")
    if st.button("Download high-quality posters", key="download_tmdb_posters", type="primary"):
        progress = st.progress(0)
        try:
            result = download_tmdb_posters(
                movies,
                tmdb_token,
                Path(__file__).resolve().parent / "static" / "tmdb_posters",
                progress.progress,
            )
        except TMDBPosterError as exc:
            st.error(str(exc))
        else:
            st.success(f"Downloaded {result['downloaded']} posters; {result['skipped']} already had high-quality posters.")
            if result["not_found"]:
                st.warning("No matching TMDB poster was found for: " + ", ".join(result["not_found"][:10]))
            st.rerun()
    with st.container(key="panel"):
        f1, f2 = st.columns(2)
        ratings_file = f1.file_uploader("ratings.csv", type="csv")
        movies_file = f2.file_uploader("movies.csv", type="csv")
        do_import = st.button("Import dataset", key="do_import", type="primary")
    if do_import:
        if ratings_file and movies_file:
            try:
                with st.spinner("Importing…"):
                    u, m, r = load_movielens_uploads(ratings_file, movies_file)
                    save_dataset(DB_PATH, u, m, r)
                    cleared = auth.clear_account_ratings(DB_PATH)   # film ids may now mean different films
                    load_into_state(u, m, r)
                st.session_state.last_recs, st.session_state.last_uid = pd.DataFrame(), None
                st.session_state.eval, st.session_state.watchlist = None, []
                st.session_state.flash = (f"Imported {len(r):,} ratings, {len(u):,} viewers and {len(m):,} movies."
                                          + (f" Your {cleared} saved account ratings were cleared because film ids changed."
                                             if cleared else ""))
                st.rerun()
            except Exception as e:
                st.error(f"Could not import files: {e}")
        else:
            st.error("Please upload both CSV files.")
    section("Database preview")
    t1, t2, t3 = st.tabs(["Viewers", "Movies", "Ratings"])
    with t1:
        st.dataframe(users.head(15), hide_index=True, **DF)
    with t2:
        st.dataframe(movies.head(15), hide_index=True, **DF)
    with t3:
        st.dataframe(ratings.head(15), hide_index=True, **DF)

# ----------------------------------------------------------------- LOGIN
elif page == "Login":
    _, mid_col, _ = st.columns([1, 1.2, 1])
    with mid_col:
        with st.container(key="auth_card"):
            if st.session_state.user:
                st.markdown(ui.auth_header_html(f"Hi, {st.session_state.user}",
                            "You are logged in. Your My List is saved to your account."), unsafe_allow_html=True)
                st.button("Log out", key="auth_logout", on_click=logout, **BTN)
            else:
                st.markdown(ui.auth_header_html("Welcome to CineMatch",
                            "Log in to keep your My List across visits."), unsafe_allow_html=True)
                tab_in, tab_up = st.tabs(["Log in", "Sign up"])
                with tab_in:
                    login_user = st.text_input("Username", key="login_user")
                    login_pass = st.text_input("Password", type="password", key="login_pass")
                    if st.button("Log in", key="do_login", type="primary", **BTN):
                        who = auth.verify(DB_PATH, login_user, login_pass)
                        if who:
                            sign_in(who)
                            st.rerun()
                        else:
                            st.error("Wrong username or password.")
                with tab_up:
                    new_user = st.text_input("Choose a username", key="signup_user")
                    new_pass = st.text_input("Choose a password", type="password", key="signup_pass")
                    new_pass2 = st.text_input("Repeat password", type="password", key="signup_pass2")
                    if st.button("Create account", key="do_signup", type="primary", **BTN):
                        if new_pass != new_pass2:
                            st.error("Passwords do not match.")
                        else:
                            ok, msg = auth.register(DB_PATH, new_user, new_pass)
                            if ok:
                                sign_in(msg)
                                st.rerun()
                            else:
                                st.error(msg)

# ------------------------------------------------------ SERIES / TV SHOWS
elif page in ("Series", "TV Shows"):
    st.markdown(ui.page_hero_html("Coming soon", f"Your next binge starts <em>here</em>",
                f"{page} is ready for a catalogue. The current dataset contains movies only, so nothing is listed yet."),
                unsafe_allow_html=True)
    st.write("")
    st.button("Browse movies", key="soon_browse", type="primary", on_click=go, args=("Browse",), **BTN)

st.markdown(ui.footer_html(), unsafe_allow_html=True)
