"""Streamlit interface for Movie Collection Manager."""

from html import escape

import streamlit as st
import streamlit.components.v1 as components

from db import add_movie, delete_movie, get_genre_summary, get_movies, get_overview
from movie_lookup import MovieCatalogUnavailable, fetch_movie_details, search_movies

st.set_page_config(page_title="ReelShelf | Movie Collection", page_icon="🎬", layout="wide", initial_sidebar_state="expanded")

GENRES = ["Action", "Comedy", "Drama", "Thriller", "Science Fiction", "Adventure", "Animation", "Documentary", "Fantasy", "Horror", "Romance", "Other"]
NAV_ITEMS = ["Overview", "Add a movie", "Browse collection", "Insights"]


@st.cache_data(ttl=3600, show_spinner=False)
def cached_movie_search(query: str) -> list[dict]:
    return search_movies(query)


@st.cache_data(ttl=86400, show_spinner=False)
def cached_movie_details(imdb_id: str, fallback_year: int | None) -> dict:
    return fetch_movie_details(imdb_id, fallback_year=fallback_year)


def render_recent_carousel(movies: list[dict]) -> None:
    """Render a title-only, draggable circular carousel inspired by React Bits."""
    if not movies:
        st.markdown('<div class="home-empty">Your first title is waiting in the wings. Add a movie to start the show.</div>', unsafe_allow_html=True)
        return

    cards = "".join(
        f'<button class="carousel-card" type="button" data-index="{index}" aria-label="Focus {escape(movie["movie_name"])}"><span>{escape(movie["movie_name"])}</span></button>'
        for index, movie in enumerate(movies)
    )
    carousel_html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{{box-sizing:border-box}} html,body{{margin:0;width:100%;background:transparent;font-family:Segoe UI,Arial,sans-serif}}
.carousel-shell{{position:relative;overflow:hidden;height:382px;padding:17px 19px 12px;border:1px solid #3b474d;border-radius:18px;background:radial-gradient(ellipse at 50% 38%,#34434a 0%,#253139 48%,#1c262c 100%);color:#f7f2e9;box-shadow:0 12px 28px rgba(20,29,34,.18)}}
.carousel-shell:before{{content:"";position:absolute;inset:-140px auto auto 50%;width:480px;height:310px;transform:translateX(-50%);border:1px solid rgba(255,255,255,.055);border-radius:50%;box-shadow:0 0 0 28px rgba(255,255,255,.018),0 0 0 67px rgba(255,255,255,.012);pointer-events:none}}
.carousel-head{{position:relative;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:12px;height:35px;color:#d9dedb}}
.carousel-label{{color:#f0ae79;font-size:11px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}}
.carousel-instructions{{color:#aab5b4;font-size:11px;letter-spacing:.04em}}
.carousel-controls{{display:flex;gap:7px}}
.carousel-control{{display:grid;width:31px;height:31px;place-items:center;border:1px solid #59666a;border-radius:9px;background:#303d43;color:#f4eee4;font-size:17px;line-height:1;cursor:pointer;transition:background .18s ease,border-color .18s ease,transform .18s ease}}
.carousel-control:hover{{transform:translateY(-1px);border-color:#e9a56d;background:#46545a}}
.carousel-viewport{{position:relative;height:292px;overflow:hidden;perspective:1150px;perspective-origin:50% 47%;touch-action:pan-y;cursor:grab;outline:none}}
.carousel-viewport:active{{cursor:grabbing}}
.carousel-viewport:focus-visible{{outline:2px solid #e9a56d;outline-offset:-4px;border-radius:12px}}
.carousel-stage{{position:absolute;inset:0;transform-style:preserve-3d;transform:rotateX(-4deg)}}
.carousel-ring{{position:absolute;top:50%;left:50%;width:0;height:0;transform-style:preserve-3d}}
.carousel-card{{position:absolute;top:0;left:0;display:flex;width:230px;height:148px;align-items:center;justify-content:flex-start;padding:22px;border:1px solid #647177;border-radius:15px;background:linear-gradient(145deg,#425159 0%,#303d44 72%,#29353b 100%);box-shadow:0 15px 26px rgba(0,0,0,.3),inset 0 1px rgba(255,255,255,.1);color:#f7f2e9;text-align:left;backface-visibility:hidden;transform-style:preserve-3d;user-select:none;cursor:pointer;transition:background .32s ease,border-color .32s ease,box-shadow .32s ease}}
.carousel-card:before{{content:"";position:absolute;top:15px;bottom:15px;left:0;width:4px;border-radius:0 4px 4px 0;background:#e9a56d}}
.carousel-card span{{display:-webkit-box;overflow:hidden;width:100%;color:inherit;font-size:20px;font-weight:760;line-height:1.24;letter-spacing:-.025em;-webkit-box-orient:vertical;-webkit-line-clamp:3}}
.carousel-card.is-active{{border-color:#f0b57f;background:linear-gradient(145deg,#fff3e3 0%,#e9d7c2 100%);box-shadow:0 23px 45px rgba(0,0,0,.4),0 0 0 1px rgba(240,181,127,.35);color:#202a30}}
.carousel-card.is-active:before{{background:#a94f2b}}
.carousel-foot{{position:relative;z-index:5;display:flex;align-items:center;justify-content:space-between;color:#aeb9b7;font-size:10px;letter-spacing:.11em;text-transform:uppercase}}
.carousel-index{{color:#f0ae79;font-weight:800}}
@media(max-width:600px){{.carousel-shell{{height:360px;padding:14px 12px 10px}}.carousel-viewport{{height:274px}}.carousel-card{{width:204px;height:136px;padding:18px}}.carousel-card span{{font-size:18px}}.carousel-instructions{{display:none}}}}
@media(prefers-reduced-motion:reduce){{.carousel-card,.carousel-control{{transition:none}}}}
</style></head><body>
<section class="carousel-shell" aria-label="Recently added movie titles">
  <div class="carousel-head"><div class="carousel-label">RECENT REELS</div><div class="carousel-instructions">DRAG · SCROLL · CLICK TO FOCUS</div><div class="carousel-controls"><button class="carousel-control" id="prev" aria-label="Previous movie">‹</button><button class="carousel-control" id="next" aria-label="Next movie">›</button></div></div>
  <div class="carousel-viewport" tabindex="0" role="group" aria-label="Draggable circular movie carousel"><div class="carousel-stage"><div class="carousel-ring">{cards}</div></div></div>
  <div class="carousel-foot"><span>YOUR LATEST ADDITIONS</span><span class="carousel-index" aria-live="polite">01 / {len(movies):02d}</span></div>
</section>
<script>
(() => {{
  const viewport = document.querySelector('.carousel-viewport');
  const ring = document.querySelector('.carousel-ring');
  const cards = [...document.querySelectorAll('.carousel-card')];
  const counter = document.querySelector('.carousel-index');
  const count = cards.length;
  const step = 360 / count;
  const radius = count === 1 ? 0 : count === 2 ? 148 : Math.max(155, (230 + 28) / (2 * Math.tan(Math.PI / count)));
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let angle = 0, velocity = 0, lastTime = performance.now(), pointerDown = false, snapAfterDrag = false;
  let startX = 0, lastX = 0, lastMove = 0, moved = false, hovered = false;
  let activeIndex = 0;

  function wrap(degrees) {{ return ((degrees % 360) + 360) % 360; }}
  function render() {{
    cards.forEach((card, index) => {{
      const cardAngle = index * step + angle;
      const radians = cardAngle * Math.PI / 180;
      const depth = Math.cos(radians);
      const distance = Math.abs(wrap(cardAngle + 180) - 180);
      const scale = .82 + Math.max(0, depth) * .22;
      card.style.transform = `translate(-50%,-50%) rotateY(${{cardAngle}}deg) translateZ(${{radius}}px) scale(${{scale}})`;
      card.style.opacity = String(.34 + Math.max(0, depth) * .66);
      card.style.zIndex = String(Math.round((depth + 1) * 50));
      card.classList.toggle('is-active', distance < step * .48);
    }});
    activeIndex = count ? Math.round(wrap(-angle) / step) % count : 0;
    counter.textContent = `${{String(activeIndex + 1).padStart(2, '0')}} / ${{String(count).padStart(2, '0')}}`;
  }}
  function focusIndex(index) {{ angle = -index * step; velocity = 0; snapAfterDrag = false; render(); }}
  function tick(now) {{
    const dt = Math.min((now - lastTime) / 1000, .04); lastTime = now;
    if (!pointerDown && !hovered) {{
      angle += velocity * dt;
      velocity *= Math.pow(.94, dt * 60);
      if (Math.abs(velocity) < .35) {{
        velocity = 0;
        if (snapAfterDrag && count > 1) {{
          const target = -Math.round(angle / step) * step;
          const difference = target - angle;
          angle += difference * Math.min(1, dt * 7);
          if (Math.abs(difference) < .35) {{ angle = target; snapAfterDrag = false; }}
        }} else if (!reducedMotion && count > 1) angle -= 7 * dt;
      }}
    }}
    render(); requestAnimationFrame(tick);
  }}
  viewport.addEventListener('pointerdown', event => {{ pointerDown = true; snapAfterDrag = false; moved = false; startX = lastX = event.clientX; lastMove = performance.now(); velocity = 0; viewport.setPointerCapture(event.pointerId); }});
  viewport.addEventListener('pointermove', event => {{
    if (!pointerDown) return;
    const dx = event.clientX - lastX; const now = performance.now(); const elapsed = Math.max(1, now - lastMove);
    if (Math.abs(event.clientX - startX) > 4) moved = true;
    angle += dx * .38; velocity = Math.max(-150, Math.min(150, (dx / elapsed) * 85)); lastX = event.clientX; lastMove = now;
  }});
  viewport.addEventListener('pointerup', () => {{ pointerDown = false; snapAfterDrag = moved; }});
  viewport.addEventListener('pointercancel', () => {{ pointerDown = false; }});
  viewport.addEventListener('mouseenter', () => {{ hovered = true; }});
  viewport.addEventListener('mouseleave', () => {{ hovered = false; }});
  viewport.addEventListener('wheel', event => {{ angle -= Math.sign(event.deltaY || event.deltaX) * step; velocity = 0; snapAfterDrag = false; event.preventDefault(); }}, {{passive:false}});
  cards.forEach(card => card.addEventListener('click', () => {{ if (!moved) focusIndex(Number(card.dataset.index)); moved = false; }}));
  document.getElementById('prev').addEventListener('click', () => {{ angle += step; velocity = 0; snapAfterDrag = false; render(); }});
  document.getElementById('next').addEventListener('click', () => {{ angle -= step; velocity = 0; snapAfterDrag = false; render(); }});
  viewport.addEventListener('keydown', event => {{ if (event.key === 'ArrowLeft') {{ angle += step; render(); }} if (event.key === 'ArrowRight') {{ angle -= step; render(); }} }});
  render(); requestAnimationFrame(tick);
}})();
</script></body></html>"""
    components.html(carousel_html, height=402, scrolling=False)


def clear_movie_selection() -> None:
    st.session_state["selected_movie"] = None
    st.session_state["movie_metadata_id"] = None
    st.session_state["movie_name_locked"] = ""
    st.session_state["release_year_input"] = 2020
    st.session_state["genre_input"] = "Other"

st.markdown(
    """
    <style>
    :root { --ink:#202a30; --muted:#536169; --paper:#f5f4f0; --surface:#ffffff; --line:#e1e2dc; --accent:#a94f2b; --accent-hover:#873d21; --sidebar:#202b32; }
    .stApp { background:var(--paper); color:var(--ink); font-family:'Segoe UI',system-ui,sans-serif; }
    [data-testid="stHeader"] { background:var(--paper); }
    [data-testid="stMain"] { background:var(--paper); }
    [data-testid="stMainBlockContainer"] { padding-top:2.25rem; padding-bottom:3rem; }
    [data-testid="stSidebar"] { background:var(--sidebar); border-right:0; }
    [data-testid="stSidebar"] section { background:var(--sidebar); }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#f4f1e9; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#c5cfce; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label { padding:9px 11px; margin:2px 0; border-radius:8px; border:1px solid transparent; transition:background .15s ease; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:#314047; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) { background:#39494f; border-color:#59666a; }
    h1,h2,h3 { font-family:'Segoe UI',system-ui,sans-serif !important; color:var(--ink); letter-spacing:-.035em; }
    h1 { font-weight:750 !important; }
    .eyebrow { display:block; position:relative; min-height:1.45rem; overflow:visible; color:var(--accent); text-transform:uppercase; letter-spacing:.15em; font-size:.75rem; font-weight:800; line-height:1.45rem !important; padding:2px 0 4px; margin:0 0 .45rem; }
    .page-header { margin:0 0 22px; padding:4px 0 9px 16px; border-left:4px solid var(--accent); }
    .page-header .eyebrow { margin-bottom:3px; }
    .page-header h1 { margin:0 0 7px !important; color:var(--ink) !important; font-size:clamp(2rem,3.5vw,2.8rem) !important; line-height:1.08 !important; letter-spacing:-.045em !important; }
    .page-header p { margin:0 !important; color:var(--muted) !important; font-size:.96rem; line-height:1.5; }
    .subtle { color:var(--muted) !important; font-size:.96rem; line-height:1.55; }
    .brand-mark { font-family:'Segoe UI',system-ui,sans-serif; font-size:1.28rem; font-weight:750; letter-spacing:-.045em; margin:0 0 1.25rem; color:#f4f1e9; }
    .brand-mark span { color:#f0a477; }
    .side-note { color:#c5cfce; font-size:.84rem; line-height:1.65; border-top:1px solid #46545a; padding-top:1rem; margin-top:1.4rem; }
    div[data-testid="stMetric"] { position:relative; overflow:hidden; background:linear-gradient(145deg,#fff 0%,#faf8f3 100%); border:1px solid var(--line); border-radius:14px; padding:19px 21px; box-shadow:0 6px 18px rgba(32,42,48,.06); }
    div[data-testid="stMetric"]::before { content:""; position:absolute; top:0; left:0; right:0; height:3px; background:linear-gradient(90deg,#a94f2b,#e7ad6b); }
    div[data-testid="stMetricLabel"] { color:var(--muted); font-size:.74rem; font-weight:750; letter-spacing:.09em; text-transform:uppercase; }
    div[data-testid="stMetricValue"] { color:var(--ink); font-family:'Segoe UI',system-ui,sans-serif; font-size:1.9rem; font-weight:800; letter-spacing:-.04em; }
    div[data-testid="stForm"] { background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:1.35rem 1.5rem; box-shadow:0 3px 12px rgba(32,42,48,.035); }
    [data-testid="stTextInput"] label, [data-testid="stSelectbox"] label, [data-testid="stNumberInput"] label, [data-testid="stSlider"] label { color:var(--ink); font-weight:600; }
    [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { color:var(--ink); background:#fff; }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div { background:#fff; color:var(--ink); }
    .stButton > button, .stFormSubmitButton > button { border-radius:8px; font-weight:650; min-height:2.6rem; }
    .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] { color:#fff; background:var(--accent); border-color:var(--accent); }
    .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover { color:#fff; background:var(--accent-hover); border-color:var(--accent-hover); }
    [data-testid="stExpander"] { background:var(--surface); border:1px solid var(--line); border-radius:10px; }
    hr { border-color:var(--line); }
    .empty-state { background:var(--surface); border:1px dashed #c8cbc4; border-radius:12px; padding:2.3rem; text-align:center; color:var(--muted); line-height:1.6; }
    .results-banner { display:flex; align-items:center; justify-content:space-between; gap:12px; margin:12px 0 18px; padding:13px 16px; border:1px solid var(--line); border-radius:11px; background:#fff; color:var(--muted); font-size:.87rem; }
    .results-banner strong { color:var(--ink); font-size:1rem; }
    .collection-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(235px,1fr)); gap:14px; margin:12px 0 20px; }
    .movie-tile { position:relative; overflow:hidden; min-height:168px; padding:19px 20px 17px; border:1px solid #e3e0d9; border-radius:14px; background:linear-gradient(145deg,#fff 0%,#fbfaf7 100%); box-shadow:0 5px 15px rgba(32,42,48,.055); transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease; }
    .movie-tile::after { content:""; position:absolute; width:130px; height:130px; right:-66px; top:-72px; border-radius:50%; background:radial-gradient(circle,rgba(205,117,66,.18),rgba(205,117,66,0) 72%); pointer-events:none; }
    .movie-tile:hover { transform:translateY(-4px); border-color:#d6b59b; box-shadow:0 12px 25px rgba(32,42,48,.11); }
    .movie-tile-head { display:flex; align-items:center; justify-content:space-between; gap:10px; margin-bottom:17px; }
    .movie-number { color:#788187; font-size:.72rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; }
    .movie-rating { padding:6px 10px; border-radius:999px; background:#f8eadc; color:#914521; font-size:.84rem; font-weight:800; white-space:nowrap; }
    .movie-tile-title { display:-webkit-box; overflow:hidden; min-height:2.6em; margin:0 0 11px; color:var(--ink); font-size:1.16rem; font-weight:750; line-height:1.3; letter-spacing:-.025em; -webkit-box-orient:vertical; -webkit-line-clamp:2; }
    .movie-tile-meta { display:flex; align-items:center; gap:8px; color:var(--muted); font-size:.81rem; }
    .genre-chip { padding:4px 9px; border-radius:999px; background:#edf0ed; color:#3c5550; font-weight:650; }
    .rating-track { height:4px; overflow:hidden; margin-top:15px; border-radius:99px; background:#e9e8e2; }
    .rating-fill { height:100%; border-radius:inherit; background:linear-gradient(90deg,#c65c32,#e9ad69); }
    .section-kicker { margin:22px 0 11px; color:#818989; font-size:.7rem; font-weight:750; letter-spacing:.13em; text-transform:uppercase; }
    .genre-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(225px,1fr)); gap:14px; margin:12px 0 25px; }
    .genre-card { padding:18px 19px; border:1px solid #e3e0d9; border-radius:14px; background:#fff; box-shadow:0 5px 15px rgba(32,42,48,.05); transition:transform .18s ease,box-shadow .18s ease; }
    .genre-card:hover { transform:translateY(-3px); box-shadow:0 10px 22px rgba(32,42,48,.1); }
    .genre-card-head { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:16px; }
    .genre-name { color:var(--ink); font-size:1rem; font-weight:750; }
    .genre-count { padding:5px 9px; border-radius:999px; background:#f5eee5; color:#92502e; font-size:.75rem; font-weight:750; white-space:nowrap; }
    .genre-bar { height:8px; overflow:hidden; border-radius:99px; background:#efeee9; }
    .genre-bar span { display:block; height:100%; border-radius:inherit; background:linear-gradient(90deg,#a94f2b,#e4a75d); }
    .genre-stats { display:flex; justify-content:space-between; gap:12px; margin-top:15px; }
    .genre-stat { display:flex; flex-direction:column; gap:3px; }
    .genre-stat small { color:#858b89; font-size:.63rem; font-weight:750; letter-spacing:.1em; }
    .genre-stat strong { color:var(--ink); font-size:1.05rem; }
    .genre-stat:last-child { text-align:right; }
    .top-picks-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:12px; margin:12px 0; }
    .top-pick { display:flex; align-items:center; gap:14px; padding:17px; border-radius:14px; background:#24323a; color:#f7f4ed; box-shadow:0 7px 18px rgba(25,36,42,.12); }
    .top-pick-score { display:flex; flex:0 0 52px; height:52px; align-items:center; justify-content:center; border:1px solid rgba(241,179,119,.42); border-radius:15px; background:#39444a; color:#ffc184; font-size:1.05rem; font-weight:800; }
    .top-pick-title { color:#fff; font-size:1rem; font-weight:750; line-height:1.3; }
    .top-pick-meta { margin-top:5px; color:#c2cbc8; font-size:.78rem; }
    .overview-hero { position:relative; display:grid; grid-template-columns:minmax(0,1.45fr) minmax(235px,.7fr); align-items:center; gap:30px; min-height:275px; overflow:hidden; margin:0 0 15px; padding:clamp(25px,4vw,44px); border:1px solid #39464c; border-radius:20px; background:radial-gradient(ellipse at 78% 8%,#58443c 0%,transparent 36%),linear-gradient(116deg,#1c2931 0%,#263940 61%,#30363a 100%); box-shadow:0 18px 38px rgba(24,35,43,.19); }
    .overview-hero::before { content:""; position:absolute; width:410px; height:410px; right:13%; top:-265px; border:1px solid rgba(255,255,255,.09); border-radius:50%; box-shadow:0 0 0 25px rgba(255,255,255,.025),0 0 0 60px rgba(255,255,255,.02); pointer-events:none; }
    .overview-hero::after { content:""; position:absolute; width:260px; height:260px; left:44%; bottom:-220px; border:1px solid rgba(231,173,107,.22); border-radius:50%; box-shadow:0 0 0 22px rgba(231,173,107,.045),0 0 0 49px rgba(231,173,107,.03); pointer-events:none; }
    .hero-copy,.hero-showcase { position:relative; z-index:1; }
    .hero-copy .eyebrow { margin-bottom:13px; color:#f1ad7b; }
    .overview-hero h1 { max-width:680px; margin:0 0 13px !important; color:#fff !important; font-size:clamp(2.15rem,4vw,3.5rem) !important; font-weight:800 !important; line-height:1.02 !important; letter-spacing:-.055em !important; }
    .overview-hero h1 span { color:#f1ad7b; }
    .overview-hero p { max-width:560px; margin:0 !important; color:#d4dcda !important; font-size:1.02rem; line-height:1.65; }
    .hero-note { display:flex; align-items:center; gap:9px; margin-top:22px; color:#c4cecb; font-size:.77rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; }
    .hero-note::before { content:""; width:26px; height:2px; background:#e9a56d; }
    .hero-showcase { min-height:183px; box-sizing:border-box; display:flex; flex-direction:column; justify-content:space-between; overflow:hidden; padding:21px; border:1px solid #566269; border-radius:16px; background:#34434a; box-shadow:0 10px 24px rgba(9,17,22,.18); }
    .hero-showcase::after { content:""; position:absolute; width:164px; height:164px; top:-78px; right:-73px; border:18px solid rgba(241,173,123,.1); border-radius:50%; box-shadow:0 0 0 13px rgba(241,173,123,.045); pointer-events:none; }
    .hero-showcase-label { color:#f1ad7b; font-size:.67rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
    .hero-showcase-title { position:relative; z-index:1; margin:17px 0 4px; color:#fff; font-size:1.35rem; font-weight:780; line-height:1.2; letter-spacing:-.025em; }
    .hero-showcase-meta { color:#c8d1ce; font-size:.81rem; }
    .hero-showcase-score { align-self:flex-start; margin-top:17px; padding:6px 10px; border-radius:8px; background:#e9a56d; color:#202a30; font-size:.85rem; font-weight:850; }
    .home-empty { margin:9px 0 3px; padding:22px 23px; border:1px dashed #d8c6b4; border-radius:12px; background:#fbf5ec; color:#635a50; font-size:.92rem; line-height:1.55; }
    .home-section-head { display:flex; align-items:end; justify-content:space-between; gap:14px; margin:22px 0 8px; }
    .home-section-head h3 { margin:0 !important; font-size:1.32rem !important; }
    .home-picks { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:12px; margin:10px 0 18px; }
    .home-pick { display:flex; align-items:center; gap:12px; min-width:0; padding:14px 16px; border:1px solid #e1ddd5; border-radius:13px; background:#fff; box-shadow:0 4px 14px rgba(32,42,48,.045); }
    .home-pick-rank { color:#b05b33; font-size:.68rem; font-weight:850; letter-spacing:.12em; }
    .home-pick-title { overflow:hidden; color:var(--ink); font-size:.91rem; font-weight:750; text-overflow:ellipsis; white-space:nowrap; }
    .home-pick-meta { margin-top:3px; color:var(--muted); font-size:.74rem; }
    @media (max-width: 900px) { .overview-hero { grid-template-columns:1fr; gap:21px; } .hero-showcase { min-height:150px; } }
    @media (max-width: 760px) { [data-testid="stMainBlockContainer"] { padding:1.25rem 1rem 2rem; } div[data-testid="stMetric"] { padding:14px; } .overview-hero { padding:24px 21px; } .home-section-head { align-items:flex-start; flex-direction:column; } }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown('<div class="brand-mark">Reel<span>Shelf</span> <span style="font-size:.75rem;color:#bac4c3;font-weight:500;letter-spacing:0">by your collection</span></div>', unsafe_allow_html=True)
    st.caption("YOUR PERSONAL FILM LIBRARY")
    target_page = st.session_state.pop("page_target", "Overview")
    if "navigation" not in st.session_state:
        st.session_state["navigation"] = target_page
    elif target_page != "Overview":
        st.session_state["navigation"] = target_page
    page = st.radio("Navigate", NAV_ITEMS, key="navigation", label_visibility="collapsed")
    st.markdown('<div class="side-note">A thoughtful home for every film you own.<br><br>Ratings are scored out of 10. Your collection stays in a local SQLite database.<br><br><span style="color:#a9cbb4">●</span> SQLite connected · movies.db</div>', unsafe_allow_html=True)

overview = get_overview()
total = overview["movie_count"]

if page == "Overview":
    featured_movie = overview["highest_rated"][0] if overview["highest_rated"] else None
    if featured_movie:
        hero_title = escape(featured_movie["movie_name"])
        hero_meta = f'{escape(featured_movie["genre"])} · {featured_movie["release_year"]}'
        hero_score = f'★ {featured_movie["rating"]:.1f} / 10'
        hero_label = "YOUR HIGHEST-RATED FILM"
    else:
        hero_title = "Your first film is the headliner"
        hero_meta = "Start building a collection worth revisiting"
        hero_score = "YOUR COLLECTION STARTS HERE"
        hero_label = "THE FEATURED SPOT"
    st.markdown(
        f'<section class="overview-hero"><div class="hero-copy"><div class="eyebrow">REELSHELF · YOUR PRIVATE SCREENING ROOM</div><h1>Your movie universe.<br><span>Now showing.</span></h1><p>Every favorite, every rating, every rewatch-worthy story — all in one place.</p><div class="hero-note">{total:,} titles in your collection</div></div><div class="hero-showcase"><div class="hero-showcase-label">{hero_label}</div><div><div class="hero-showcase-title">{hero_title}</div><div class="hero-showcase-meta">{hero_meta}</div></div><div class="hero-showcase-score">{hero_score}</div></div></section>',
        unsafe_allow_html=True,
    )
    add_col, browse_col = st.columns(2)
    with add_col:
        if st.button("＋  Add a movie", type="primary"):
            st.session_state["page_target"] = "Add a movie"
            st.rerun()
    with browse_col:
        if st.button("Browse collection  →"):
            st.session_state["page_target"] = "Browse collection"
            st.rerun()
    st.write("")
    st.markdown('<div class="section-kicker">THE COLLECTION, AT A GLANCE</div>', unsafe_allow_html=True)
    metric_cols = st.columns(3)
    metric_cols[0].metric("Titles collected", f"{total:,}", help="Movies saved in your library")
    metric_cols[1].metric("Average rating / 10", f"{overview['average_rating']:.1f}" if overview["average_rating"] is not None else "—", help="Your average personal rating")
    metric_cols[2].metric("Genres explored", overview["genre_count"], help="Different genres represented")
    st.write("")
    st.markdown(
        '<div class="home-section-head"><div><div class="section-kicker">FRESH OFF YOUR SHELF</div><h3>Recently added</h3></div></div>',
        unsafe_allow_html=True,
    )
    recent = get_movies(sort_by="Newest added")[:5]
    render_recent_carousel(recent)
    top_cards = []
    top_movies = get_movies(sort_by="Highest rating")[:3]
    for rank, movie in enumerate(top_movies, start=1):
        top_cards.append(
            f'<article class="home-pick"><span class="home-pick-rank">TOP {rank:02d}</span><div style="min-width:0"><div class="home-pick-title">{escape(movie["movie_name"])}</div><div class="home-pick-meta">{escape(movie["genre"])} · {movie["release_year"]} &nbsp; · &nbsp; ★ {movie["rating"]:.1f}</div></div></article>'
        )
    if top_cards:
        st.markdown(
            f'<div class="home-section-head"><div><div class="section-kicker">THE CROWD FAVORITES</div><h3>Highest rated in your collection</h3></div></div><div class="home-picks">{"".join(top_cards)}</div>',
            unsafe_allow_html=True,
        )
elif page == "Add a movie":
    st.markdown(
        '<header class="page-header"><div class="eyebrow">GROW YOUR SHELF</div><h1>Add a movie</h1><p>Search for a movie, select the matching title, then save it to your collection.</p></header>',
        unsafe_allow_html=True,
    )
    last_added_movie = st.session_state.pop("last_added_movie", None)
    if st.session_state.pop("clear_movie_after_save", False):
        clear_movie_selection()
        st.session_state["movie_search_query"] = ""
    if "selected_movie" not in st.session_state:
        st.session_state["selected_movie"] = None
    if "movie_name_locked" not in st.session_state:
        st.session_state["movie_name_locked"] = ""
    if "release_year_input" not in st.session_state:
        st.session_state["release_year_input"] = 2020
    if "genre_input" not in st.session_state:
        st.session_state["genre_input"] = "Other"
    if "movie_metadata_id" not in st.session_state:
        st.session_state["movie_metadata_id"] = None

    query = st.text_input(
        "Movie title",
        key="movie_search_query",
        placeholder="Start typing, for example: Arrival",
        max_chars=80,
        on_change=clear_movie_selection,
        help="Choose a matching catalog title to fill in its details.",
    )
    selected_movie = st.session_state.get("selected_movie")
    if len(query.strip()) >= 2 and not selected_movie:
        try:
            with st.spinner("Finding matching movie titles…"):
                suggestions = cached_movie_search(query.strip())
            lookup_error = False
        except MovieCatalogUnavailable:
            suggestions = []
            lookup_error = True

        if lookup_error:
            st.error("The movie catalog could not be reached. Check your internet connection and retry.")
            if st.button("Retry title search"):
                cached_movie_search.clear()
                st.rerun()
        elif suggestions:
            st.caption("Choose the correct match:")
            for suggestion in suggestions:
                result_col, select_col = st.columns([5, 1], vertical_alignment="center")
                year_label = str(suggestion["year"]) if suggestion["year"] else "Year unavailable"
                result_col.markdown(f"**{escape(suggestion['title'])}** &nbsp; <span class='subtle'>({year_label})</span>", unsafe_allow_html=True)
                if select_col.button("Select", key=f"select_movie_{suggestion['id']}"):
                    st.session_state["selected_movie"] = suggestion
                    st.session_state["movie_name_locked"] = suggestion["title"]
                    st.session_state["release_year_input"] = suggestion["year"] or 2020
                    st.session_state["genre_input"] = "Other"
                    st.session_state["movie_metadata_id"] = None
                    st.rerun()
        else:
            st.info("No movie matched that search. Try a longer title or add the release year to your search.")
    elif len(query.strip()) < 2:
        st.caption("Enter at least two characters to see matching movies.")

    selected_movie = st.session_state.get("selected_movie")
    movie_details = None
    if selected_movie:
        try:
            with st.spinner("Loading release year and genre…"):
                movie_details = cached_movie_details(selected_movie["id"], selected_movie["year"])
        except MovieCatalogUnavailable:
            pass
        if st.session_state.get("movie_metadata_id") != selected_movie["id"]:
            st.session_state["movie_metadata_id"] = selected_movie["id"]
            st.session_state["release_year_input"] = (
                (movie_details or {}).get("year") or selected_movie["year"] or 2020
            )
            st.session_state["genre_input"] = (movie_details or {}).get("genre") or "Other"
        if movie_details:
            st.success(
                f"Selected: {selected_movie['title']} · {st.session_state['release_year_input']} · {st.session_state['genre_input']}"
            )
            if st.session_state["genre_input"] == "Other":
                st.caption("The catalog genre isn't one of the app's categories, so it is saved as Other.")
        else:
            st.info("Movie details could not be loaded. You can still add the title and fill in its year and genre.")
            if st.button("Retry movie details"):
                cached_movie_details.clear()
                st.session_state["movie_metadata_id"] = None
                st.rerun()

    with st.form("add_movie_form", clear_on_submit=True):
        movie_name = st.text_input("Selected movie", key="movie_name_locked", disabled=True, placeholder="Choose a catalog result above")
        c1, c2 = st.columns(2)
        genre = c1.selectbox("Genre", GENRES, key="genre_input", disabled=not bool(selected_movie))
        release_year = c2.number_input("Release year", min_value=1888, max_value=2100, step=1, key="release_year_input", disabled=not bool(selected_movie))
        rating = st.slider("Your rating", min_value=0.0, max_value=10.0, value=7.5, step=0.5, help="Choose a rating from 0 to 10.")
        submitted = st.form_submit_button("Save movie", type="primary", use_container_width=True, disabled=not bool(selected_movie))
    if submitted:
        new_id = add_movie(
            movie_name,
            genre,
            rating,
            int(release_year),
        )
        st.session_state["last_added_movie"] = {"title": movie_name, "id": new_id}
        st.session_state["clear_movie_after_save"] = True
        st.rerun()
    if last_added_movie:
        st.success(f"{last_added_movie['title']} was added to your collection (record #{last_added_movie['id']}).")
        st.balloons()

elif page == "Browse collection":
    st.markdown(
        f'<header class="page-header"><div class="eyebrow">EVERY FILM, IN ONE PLACE</div><h1>Browse your collection</h1><p>{total:,} {"movie" if total == 1 else "movies"} on your shelf.</p></header>',
        unsafe_allow_html=True,
    )
    filters = st.columns([1.5, 1, 1])
    search = filters[0].text_input("Search titles", placeholder="Find a movie…")
    genre_filter = filters[1].selectbox("Genre", ["All genres", *GENRES])
    sort_by = filters[2].selectbox("Sort by", ["Newest added", "Title A–Z", "Highest rating", "Release year"])
    movies = get_movies(search, genre_filter, sort_by)
    st.markdown(
        f'<div class="results-banner"><span>YOUR LIBRARY</span><span><strong>{len(movies)}</strong> {"movie" if len(movies) == 1 else "movies"} shown · sorted by {escape(sort_by.lower())}</span></div>',
        unsafe_allow_html=True,
    )
    if movies:
        movie_cards = []
        for movie in movies:
            title = escape(movie["movie_name"])
            genre = escape(movie["genre"])
            rating = float(movie["rating"])
            rating_width = min(100, max(0, rating * 10))
            movie_cards.append(
                f'<article class="movie-tile"><div class="movie-tile-head"><span class="movie-number">FILM · {movie["movie_id"]:03d}</span><span class="movie-rating">★ {rating:.1f}<span style="font-weight:500"> / 10</span></span></div><h3 class="movie-tile-title">{title}</h3><div class="movie-tile-meta"><span class="genre-chip">{genre}</span><span>{movie["release_year"]}</span></div><div class="rating-track"><div class="rating-fill" style="width:{rating_width:.0f}%"></div></div></article>'
            )
        st.markdown(f'<div class="collection-grid">{"".join(movie_cards)}</div>', unsafe_allow_html=True)
        with st.expander("Remove a movie"):
            delete_choices = {f"{m['movie_name']} ({m['release_year']}) · #{m['movie_id']}": m["movie_id"] for m in movies}
            choice = st.selectbox("Select a record", list(delete_choices))
            if st.button("Delete selected movie"):
                delete_movie(delete_choices[choice])
                st.success("Movie removed from your collection.")
                st.rerun()
    else:
        st.markdown('<div class="empty-state">No movies match these filters.</div>', unsafe_allow_html=True)

else:
    st.markdown(
        '<header class="page-header"><div class="eyebrow">KNOW YOUR COLLECTION</div><h1>Collection insights</h1><p>A closer look at your ratings and the genres on your shelf.</p></header>',
        unsafe_allow_html=True,
    )
    summary = get_genre_summary()
    c1, c2, c3 = st.columns(3)
    c1.metric("Average rating / 10", f"{overview['average_rating']:.1f}" if overview["average_rating"] is not None else "—")
    c2.metric("Top rating / 10", f"{overview['highest_rated'][0]['rating']:.1f}" if overview["highest_rated"] else "—")
    c3.metric("Total movies", f"{total:,}")
    st.write("")
    st.markdown('<div class="section-kicker">COLLECTION BREAKDOWN</div>', unsafe_allow_html=True)
    st.subheader("Genres across your shelf")
    if summary:
        max_count = max(int(item["movie_count"]) for item in summary)
        genre_cards = []
        for item in summary:
            genre = escape(item["genre"])
            count = int(item["movie_count"])
            relative_width = count / max_count * 100 if max_count else 0
            average_rating = float(item["average_rating"] or 0)
            top_rating = float(item["top_rating"] or 0)
            genre_cards.append(
                f'<article class="genre-card"><div class="genre-card-head"><span class="genre-name">{genre}</span><span class="genre-count">{count} {"film" if count == 1 else "films"}</span></div><div class="genre-bar" role="img" aria-label="Relative collection size: {relative_width:.0f}%"><span style="width:{relative_width:.0f}%"></span></div><div class="genre-stats"><div class="genre-stat"><small>AVERAGE RATING</small><strong>{average_rating:.1f}<span style="font-size:.72rem;color:#858b89;font-weight:600"> / 10</span></strong></div><div class="genre-stat"><small>TOP RATING</small><strong>★ {top_rating:.1f}</strong></div></div></article>'
            )
        st.markdown(f'<div class="genre-grid">{"".join(genre_cards)}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-state">Add a few movies to see your genre summary.</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-kicker">THE CROWD FAVORITES</div>', unsafe_allow_html=True)
    st.subheader("Highest rated movie")
    if overview["highest_rated"]:
        top_pick_cards = []
        for movie in overview["highest_rated"]:
            top_pick_cards.append(
                f'<article class="top-pick"><div class="top-pick-score">★ {movie["rating"]:.1f}</div><div><div class="top-pick-title">{escape(movie["movie_name"])}</div><div class="top-pick-meta">{escape(movie["genre"])} · {movie["release_year"]}</div></div></article>'
            )
        st.markdown(f'<div class="top-picks-grid">{"".join(top_pick_cards)}</div>', unsafe_allow_html=True)
    else:
        st.caption("Highest-rated movies will appear here after the first entry.")
