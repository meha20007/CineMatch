"""Pure HTML builders for the CineMatch interface.

Nothing here imports Streamlit, so every function can be unit-tested.
All HTML is returned on a single line: blank lines would make Streamlit's
markdown parser end the HTML block early.
"""
import html
import math
import re

import pandas as pd

GENRE_PALETTES = {
    "Action": ("#3b1010", "#d2452b"), "Adventure": ("#0e2a2c", "#27a08c"),
    "Animation": ("#2b1553", "#f0703f"), "Children": ("#1a2a5a", "#f0a63f"),
    "Comedy": ("#3a2a0a", "#e8aa2f"), "Crime": ("#1b1a24", "#8a3347"),
    "Documentary": ("#14241a", "#7a9a5b"), "Drama": ("#1e1733", "#7a58b5"),
    "Family": ("#162a4a", "#e08a4a"), "Fantasy": ("#241649", "#c36bd6"),
    "Film-Noir": ("#101010", "#6a6a72"), "Horror": ("#140707", "#9a1c1c"),
    "Musical": ("#2d1236", "#e0558f"), "Mystery": ("#12182e", "#4f63b0"),
    "Romance": ("#3b1328", "#e0608c"), "Sci-Fi": ("#08172e", "#2a7fd0"),
    "Thriller": ("#10161d", "#4b6b86"), "War": ("#1e1d14", "#8a7a3a"),
    "Western": ("#2e1a0c", "#c0773a"),
    "Biography": ("#2a2216", "#b58a52"), "History": ("#2a2114", "#a8803f"),
    "IMAX": ("#0a1a2a", "#3aa0d8"), "Music": ("#2a1038", "#d04fb0"),
    "Sport": ("#0e2a1a", "#3fae5a"),
}
FALLBACK_PALETTES = [("#1c1a2e", "#5a4fcf"), ("#251616", "#c0563b"),
                     ("#10242a", "#2f8f9d"), ("#2a2312", "#c9a13c")]


def _esc(value):
    return html.escape(str(value), quote=True)


def _clean(value):
    """Turn None / NaN into an empty string."""
    if value is None:
        return ""
    try:
        if pd.isna(value):
            return ""
    except (TypeError, ValueError):
        pass
    return str(value)


def split_title(title):
    """'Interstellar (2014)' -> ('Interstellar', '2014')."""
    text = _clean(title) or "Untitled"
    match = re.match(r"^(.*?)\s*\((\d{4})\)\s*$", text)
    return (match.group(1), match.group(2)) if match else (text, "")


def genre_list(genres):
    return [g for g in _clean(genres).split("|") if g and g != "(no genres listed)"]


def genre_palette(genres, seed=0):
    """Colours depend on the movie's genre, so a film always looks the same."""
    for g in genre_list(genres):
        if g in GENRE_PALETTES:
            return GENRE_PALETTES[g]
    return FALLBACK_PALETTES[int(seed) % len(FALLBACK_PALETTES)]


def _valid_rating(rating):
    try:
        return rating is not None and pd.notna(rating) and float(rating) > 0
    except (TypeError, ValueError):
        return False


# ---------------------------------------------------------------- brand / nav
def brand_html():
    return '<div class="cm-brand"><span class="cm-wordmark">Cine<em>Match</em></span></div>'


# ------------------------------------------------------------------- headings
def section_title(title, sub=""):
    sub_html = f'<span class="cm-section-sub">{_esc(sub)}</span>' if sub else ""
    return f'<div class="cm-section"><div class="cm-section-title">{_esc(title)}</div>{sub_html}</div>'


def spotlight_html(rank, title, genres, movie_id, avg_rating, rating_count, total=5):
    """HiAnime-style spotlight text. A <style> rule hands the film's colours to the banner
    container (.st-key-hero), whose ::before / ::after pseudo-elements draw the art."""
    name, year = split_title(title)
    gl = genre_list(genres)
    c1, c2 = genre_palette(genres, movie_id)
    letter = name[:1].upper() if name[:1].isalnum() else "★"
    theme = f'<style>.st-key-hero{{--c1:{c1};--c2:{c2};--letter:"{letter}";}}</style>'
    star = f'<span class="cm-pill cm-pill-star">★ {float(avg_rating):.1f}</span>' if _valid_rating(avg_rating) else ""
    bits = "".join(f'<span class="cm-meta-bit">{_esc(x)}</span>' for x in ["▶ Movie", year] if x)
    dots = "".join(f'<i class="{"on" if i == int(rank) - 1 else ""}"></i>' for i in range(int(total)))
    return (f'{theme}<div class="cm-spot-rank">#{int(rank)} Spotlight</div>'
            f'<div class="cm-bb-title">{_esc(name)}</div>'
            f'<div class="cm-bb-meta">{bits}<span class="cm-pill cm-pill-hd">HD</span>{star}</div>'
            f'<p class="cm-lead">Rated by {int(rating_count):,} viewers. '
            f'{" · ".join(_esc(g) for g in gl[:4])}. Get picks from viewers who rate like you.</p>'
            f'<div class="cm-dots">{dots}</div>')


def page_hero_html(kicker, title_html, text):
    """Compact banner used by secondary pages. title_html may contain <em>."""
    return (f'<div class="cm-page-hero"><div class="cm-kicker"><span class="cm-dot"></span>{_esc(kicker)}</div>'
            f'<div class="cm-h2">{title_html}</div><p class="cm-lead">{_esc(text)}</p></div>')


# ----------------------------------------------------------------- movie cards
def _match_pct(rating):
    return int(round(max(0.0, min(5.0, float(rating))) / 5 * 100))


def _card_gradient(title):
    angle = 0
    for character in title:
        angle = (angle * 31 + ord(character)) % 360
    return f"linear-gradient({angle * 7 % 360}deg,#151515 0%,#090909 54%,#030303 100%)"


def poster_html(title, genres, movie_id=0, rating=None, rank=None, match=False, extra=None, note=None, status=None, poster=None):
    """Image-free movie card with a title-derived gradient and rating details."""
    name, year = split_title(title)
    gl = genre_list(genres)
    badges = []
    if _valid_rating(rating) and not match:
        badges.append(f'<span class="cm-pb cm-pb-green">★ {float(rating):.1f}</span>')
    if extra:
        badges.append(f'<span class="cm-pb cm-pb-blue">{_esc(extra)}</span>')
    if gl:
        badges.append(f'<span class="cm-pb cm-pb-pink">{_esc(gl[0])}</span>')
    badge_html = "".join(badges)
    pill = f'<span class="cm-rankpill">{int(rank):02d}</span>' if rank else ""
    meta = " · ".join(x for x in ["Movie", year] if x)
    labels = {"want": "Want to watch", "watching": "Watching", "watched": "Watched"}
    stat = f'<span class="cm-status cm-status-{status}">{labels[status]}</span>' if status in labels else ""
    note_html = f'<div class="cm-card-note">{_esc(note)}</div>' if note else ""
    match_html = ""
    if match and _valid_rating(rating):
        percent = _match_pct(rating)
        circumference = 2 * math.pi * 14
        dash = circumference * percent / 100
        match_html = (f'<div class="cm-match-ring"><svg width="38" height="38" viewBox="0 0 38 38" aria-hidden="true">'
                      f'<circle cx="19" cy="19" r="14" fill="none" stroke="rgba(255,255,255,.2)" stroke-width="4"/>'
                      f'<circle cx="19" cy="19" r="14" fill="none" stroke="#c9f16a" stroke-width="4" '
                      f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {circumference:.1f}" '
                      f'transform="rotate(-90 19 19)"/></svg>'
                      f'<small><b>{percent}%</b><br>match</small></div>')
    footer = f'<div class="cm-card-footer">{match_html}<div class="cm-card-badges">{badge_html}</div></div>'
    return (f'<div class="cm-card" style="background:{_card_gradient(name)}">'
            f'<div class="cm-card-letter" aria-hidden="true">{_esc(name[:1].upper())}</div>'
            f'<div class="cm-card-head">{pill}{stat}</div>'
            f'<div class="cm-card-body"><div class="cm-card-title" title="{_esc(name)}">{_esc(name)}</div>'
            f'<div class="cm-card-meta">{_esc(meta)}</div>{footer}{note_html}</div></div>')


def box_title(text):
    return f'<div class="cm-box-title">{_esc(text)}</div>'


def top_list_html(frame, title="Top rated"):
    """Compact, image-free ranked rows for the sidebar."""
    items = ""
    for i, (_, r) in enumerate(frame.iterrows(), start=1):
        name, year = split_title(r["title"])
        gl = genre_list(r["genres"])
        star = f'<span class="cm-pb cm-pb-green">★ {float(r["avg_rating"]):.1f}</span>' if _valid_rating(r.get("avg_rating")) else ""
        tag = f'<span class="cm-pb cm-pb-pink">{_esc(gl[0])}</span>' if gl else ""
        items += (f'<div class="cm-li"><div class="cm-li-rank">{i:02d}</div>'
                  f'<div class="cm-li-body"><div class="cm-li-title" title="{_esc(name)}">{_esc(name)}</div>'
                  f'<div class="cm-li-meta">{star}{tag}<span>{_esc(year)}</span></div></div></div>')
    return f'<div class="cm-box">{box_title(title)}{items}</div>'


# ---------------------------------------------------------------------- tiles
def stat_tile(value, label, glyph="◆"):
    return (f'<div class="cm-stat"><div class="cm-stat-glyph">{glyph}</div>'
            f'<div class="cm-stat-num">{_esc(value)}</div><div class="cm-stat-label">{_esc(label)}</div></div>')


def step_card(number, heading, text):
    return (f'<div class="cm-step"><div class="cm-step-num">{_esc(number)}</div>'
            f'<div class="cm-step-title">{_esc(heading)}</div><div class="cm-step-text">{_esc(text)}</div></div>')


def empty_state(glyph, title, text):
    return (f'<div class="cm-empty"><div class="cm-empty-glyph">{glyph}</div>'
            f'<div class="cm-empty-title">{_esc(title)}</div><div class="cm-empty-text">{_esc(text)}</div></div>')


def taste_html(viewer, rated, average, genres, label=None):
    chips = "".join(f'<span class="cm-chip cm-chip-soft">{_esc(g)}</span>' for g in genres)
    chips = chips or '<span class="cm-muted">Not enough data yet</span>'
    return (f'<div class="cm-taste"><div><div class="cm-taste-label">{_esc(label or f"Viewer {viewer}")}</div>'
            f'<div class="cm-taste-meta">{int(rated)} films rated · average ★ {float(average):.2f}</div></div>'
            f'<div class="cm-taste-chips"><span class="cm-taste-label">Leans towards</span>{chips}</div></div>')


# ----------------------------------------------------------- similarity views
def interpret_similarity(sim):
    if sim >= 0.8:
        return "Nearly identical taste"
    if sim >= 0.5:
        return "Similar taste"
    if sim >= 0.2:
        return "Slightly aligned"
    if sim > -0.2:
        return "Little in common"
    if sim > -0.5:
        return "Leaning opposite"
    return "Opposite tastes"


def gauge_html(sim):
    sim = max(-1.0, min(1.0, float(sim)))
    pos = (sim + 1) / 2 * 100
    return (f'<div class="cm-gauge"><div class="cm-gauge-track"><div class="cm-gauge-mid"></div>'
            f'<div class="cm-gauge-marker" style="left:{pos:.1f}%"></div></div>'
            '<div class="cm-gauge-scale"><span>−1 Opposite</span><span>0</span><span>+1 Identical</span></div></div>')


def similarity_card(sim, common, label_a, label_b):
    return (f'<div class="cm-sim"><div class="cm-sim-label">{_esc(label_a)} × {_esc(label_b)}</div>'
            f'<div class="cm-sim-num">{sim:+.3f}</div><div class="cm-sim-verdict">{interpret_similarity(sim)}</div>'
            f'{gauge_html(sim)}<div class="cm-muted">Mean-centred cosine similarity across {int(common)} shared films.</div></div>')


def compare_rows_html(rows, label_a, label_b):
    """rows: dicts with title, a, b (raw ratings) and agree (True/False/None)."""
    def bar(value):
        width = max(0.0, min(5.0, float(value))) / 5 * 100
        return f'<div class="cm-bar"><i style="width:{width:.0f}%"></i><b>{float(value):.1f}</b></div>'

    tags = {True: ('cm-tag-agree', 'In sync'), False: ('cm-tag-split', 'Diverge'), None: ('', 'Neutral')}
    head = (f'<div class="cm-compare-head"><span>Film</span><span>{_esc(label_a)}</span>'
            f'<span>{_esc(label_b)}</span><span></span></div>')
    body = ""
    for r in rows:
        css, text = tags[r.get("agree")]
        body += (f'<div class="cm-compare-row"><div class="cm-compare-title">{_esc(r["title"])}</div>'
                 f'{bar(r["a"])}{bar(r["b"])}<div class="cm-tag {css}">{text}</div></div>')
    return f'<div class="cm-compare">{head}{body}</div>'


def histogram_html(labels, counts):
    peak = max(counts) if counts and max(counts) > 0 else 1
    cols = ""
    for label, count in zip(labels, counts):
        height = count / peak * 100
        cols += (f'<div class="cm-hist-col"><div class="cm-hist-count">{int(count)}</div>'
                 f'<div class="cm-hist-bar"><i style="height:{height:.0f}%"></i></div>'
                 f'<div class="cm-hist-label">{_esc(label)}</div></div>')
    return f'<div class="cm-hist">{cols}</div>'


def user_chip_html(username):
    """Round avatar showing the user's initial; the name appears as a tooltip."""
    return (f'<div class="cm-user"><span class="cm-avatar" title="Logged in as {_esc(username)}">'
            f'{_esc(username[:1].upper())}</span></div>')


def auth_header_html(title, text):
    return (f'<div class="cm-auth-head"><div class="cm-auth-icon">👤</div>'
            f'<div class="cm-auth-title">{_esc(title)}</div><div class="cm-muted">{_esc(text)}</div></div>')


def footer_html():
    return ('<div class="cm-footer"><span>CineMatch</span><span>Mean-centred cosine similarity · '
            'user-based collaborative filtering</span></div>')


# ------------------------------------------------------------ For You / My List
def profile_html(viewer, rated, average, bars, strength_label, strength_pct, hint, label=None):
    rows = "".join(
        f'<div class="cm-gbar"><span>{_esc(g)}</span><div><i style="width:{p}%;background:{GENRE_PALETTES.get(g, ("", "#6456e8"))[1]}"></i></div><b>{p}%</b></div>'
        for g, p in bars) or '<div class="cm-taste-meta">Not enough ratings yet</div>'
    name = label or f"Viewer {viewer}"
    badge = "ME" if label == "You" else f"V{viewer}"
    return (f'<div class="cm-prof"><div class="cm-prof-id"><div class="cm-avl">{_esc(badge)}</div><div>'
            f'<div class="cm-taste-label">{_esc(name)}</div>'
            f'<div class="cm-taste-meta">{int(rated)} films rated · average ★ {float(average):.2f}</div></div></div>'
            f'<div><div class="cm-prof-h">Your taste profile</div>{rows}</div>'
            f'<div><div class="cm-prof-h">Pick strength: {_esc(strength_label)}</div>'
            f'<div class="cm-meter"><i style="width:{int(strength_pct)}%"></i></div>'
            f'<div class="cm-taste-meta">{_esc(hint)}</div></div></div>')


_AV = ["#ffbade", "#b9e7ff", "#cae962", "#f7c66f", "#c9a6ff"]


def neighbour_html(viewer, similarity, common, loved, slot=0, label=None):
    """A 'viewer like you' card: similarity % and tiny posters of films you both liked."""
    minis = "".join(f'<div style="background:linear-gradient(160deg,{a},{b})" title="{_esc(t)}"></div>' for t, a, b in loved)
    both = f'<div class="cm-ng-sub">You both liked</div><div class="cm-minis">{minis}</div>' if loved else \
        f'<div class="cm-ng-sub">{int(common)} films rated in common</div>'
    name = label or f"Viewer {viewer}"
    short = "M" + str(int(viewer) - 1_000_000) if int(viewer) >= 1_000_000 else f"V{viewer}"
    return (f'<div class="cm-ng"><div class="cm-ng-top"><div class="cm-av2" style="background:{_AV[slot % len(_AV)]}">{_esc(short)}</div>'
            f'<div><div class="cm-ng-name">{_esc(name)}</div>'
            f'<div class="cm-ng-sim">{int(round(max(0.0, similarity) * 100))}% similar to you</div></div></div>{both}</div>')


def upnext_html(title, genres, movie_id, rating, count, status):
    name, year = split_title(title)
    c1, c2 = genre_palette(genres, movie_id)
    gl = " · ".join(genre_list(genres)[:3])
    bits = " · ".join(x for x in [gl, year, f"★ {float(rating):.1f}" if _valid_rating(rating) else ""] if x)
    state = "Watching now" if status == "watching" else "Pinned by you"
    return (f'<div class="cm-upnext"><div class="cm-upnext-art" style="--c1:{c1};--c2:{c2}">{_esc(name[:1].upper())}</div>'
            f'<div><div class="cm-upnext-tag">Up next · {state}</div><div class="cm-upnext-title">{_esc(name)}</div>'
            f'<div class="cm-taste-meta">{_esc(bits)}</div></div></div>')
