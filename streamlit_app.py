import json
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Problem Explorer",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"About": "37 sustainability & social innovation case studies."},
)

DATA_PATH = Path(__file__).parent / "data.json"
PROBLEMS = json.loads(DATA_PATH.read_text(encoding="utf-8"))
CARDS_DIR = Path(__file__).parent / "cards"  # card artwork, one image per problem number

CATEGORIES = [
    "All",
    "Design & Durability",
    "Environment & Resources",
    "Market & Economy",
    "Society & Ethics",
    "Operations & Behavior",
]
# Pastel palette, one family per problem category:
#   bg = card tint, accent = borders & pills, ink = readable text on the tint
CAT_COLORS = {
    "Design & Durability":     {"bg": "#fff3e2", "accent": "#f8cf98", "ink": "#8a5212"},
    "Environment & Resources": {"bg": "#e8f6ee", "accent": "#a6dcbf", "ink": "#1f6e4a"},
    "Market & Economy":        {"bg": "#f0ecfb", "accent": "#c9bdf0", "ink": "#523e9c"},
    "Society & Ethics":        {"bg": "#fdeaf0", "accent": "#f3b8cb", "ink": "#9b3358"},
    "Operations & Behavior":   {"bg": "#e7f1fb", "accent": "#aecdee", "ink": "#285d93"},
}


def cat_vars(category: str) -> str:
    c = CAT_COLORS[category]
    return f"--cat-bg:{c['bg']};--cat-accent:{c['accent']};--cat-ink:{c['ink']}"


st.markdown(
    """
<style>
:root { --fg:#1f2933; --muted:#52606d; --dim:#7b8794; --bg-card:#fafbfc; --border:#e4e7eb; }
.stApp { background:#ffffff; }
.block-container { padding-top: 2rem; max-width: 1400px; }
h1, h2, h3, h4, h5, h6, p, li, span, div { color: var(--fg); }
[data-testid="stMarkdownContainer"] p { color: var(--fg); }

.card {
  background: var(--cat-bg, var(--bg-card));
  border: 1px solid var(--cat-accent, var(--border));
  border-top: 4px solid var(--cat-accent, #cbd2d9);
  border-radius: 12px;
  padding: 16px 18px 12px;
  margin-bottom: 8px;
  min-height: 155px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.card-meta {
  background: var(--cat-bg); border: 1px solid var(--cat-accent); border-radius: 10px;
  padding: 10px 12px; margin: -6px 0 8px; display: flex; flex-direction: column; gap: 8px; min-height: 84px;
}
.card-num { font-size: 11px; color: var(--cat-ink, var(--dim)); opacity: 0.7; font-weight: 600; letter-spacing: 0.1em; }
.card-title { font-size: 17px; font-weight: 600; letter-spacing: -0.01em; color: var(--fg); }
.card-example { font-size: 13px; color: var(--muted); line-height: 1.45; flex: 1; }
.card-category {
  align-self: flex-start; padding: 2px 9px; border-radius: 999px;
  background: var(--cat-accent); color: var(--cat-ink) !important;
  font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
}
.stButton > button {
  background: #ffffff !important;
  border: 1px solid var(--border) !important;
  color: var(--fg) !important;
  border-radius: 8px !important;
  width: 100%;
  font-size: 13px !important;
}
.stButton > button:hover {
  background: #f2f4f7 !important;
  border-color: var(--muted) !important;
}
.stButton.primary-btn > button {
  background: var(--fg) !important;
  color: #ffffff !important;
}

.section-head {
  display: flex; align-items: center; gap: 10px;
  margin: 18px 0 12px; padding: 8px 14px;
  background: var(--cat-bg); border-left: 5px solid var(--cat-accent); border-radius: 8px;
}
.section-head .section-title { font-size: 15px; font-weight: 700; color: var(--cat-ink) !important; }
.section-head .section-count { font-size: 12px; color: var(--cat-ink) !important; opacity: 0.75; }

.detail-header {
  margin-bottom: 10px;
}
.detail-num { font-size: 12px; color: var(--dim); font-weight: 600; letter-spacing: 0.1em; }
.detail-title { font-size: 32px; font-weight: 700; letter-spacing: -0.02em; margin: 4px 0 10px; }
.detail-cat {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: var(--cat-accent);
  color: var(--cat-ink) !important;
}
.detail-example-label { font-size: 12px; color: var(--dim); text-transform: uppercase; letter-spacing: 0.08em; margin-top: 18px; font-weight: 600; }
.detail-example-val { font-size: 18px; color: var(--cat-ink) !important; font-weight: 500; margin-bottom: 6px; }
.detail-body h2 { font-size: 15px; color: var(--cat-ink); text-transform: uppercase; letter-spacing: 0.04em; margin-top: 22px; margin-bottom: 8px; }
.detail-body ul { padding-left: 20px; }
.detail-body li { margin-bottom: 4px; }

[data-testid="stSidebar"] { background: #f5f7fa; }
[data-testid="stSidebar"] .stMarkdown { color: var(--fg); }
</style>
""",
    unsafe_allow_html=True,
)


def markdown_body(text: str) -> str:
    """Our stored bodies use '## Heading' and '• Bullet' — convert to real markdown."""
    lines = []
    in_list = False
    for raw in text.split("\n"):
        line = raw.rstrip()
        if line.startswith("• "):
            lines.append("- " + line[2:])
            in_list = True
        elif line.startswith("## "):
            if in_list:
                lines.append("")
                in_list = False
            lines.append(line)
        else:
            if in_list and not line:
                in_list = False
            lines.append(line)
    return "\n".join(lines)


# Display order: grouped by category (CATEGORIES order), numeric within each group.
# Prev/next in the detail view follows this same order.
ORDERED = sorted(PROBLEMS, key=lambda p: (CATEGORIES.index(p["category"]), int(p["num"])))


def get_filtered(search: str, category: str):
    q = search.lower().strip()
    out = []
    for p in ORDERED:
        if category != "All" and p["category"] != category:
            continue
        if q:
            hay = (p["title"] + " " + p["example"] + " " + p["body"] + " " + p["category"]).lower()
            if q not in hay:
                continue
        out.append(p)
    return out


# ---------------- state + query params ----------------
qp = st.query_params
if "current" not in st.session_state:
    st.session_state.current = qp.get("p")

if "search" not in st.session_state:
    st.session_state.search = ""
if "category" not in st.session_state:
    st.session_state.category = "All"


def open_problem(num: str):
    st.session_state.current = num
    st.query_params["p"] = num


def close_problem():
    st.session_state.current = None
    if "p" in st.query_params:
        del st.query_params["p"]


# ---------------- header ----------------
top_l, top_r = st.columns([3, 2])
with top_l:
    st.markdown(
        "<h1 style='margin-bottom:0;font-size:28px'>Problem <span style='color:#1f6e4a'>Explorer</span></h1>"
        "<p style='color:#52606d;margin-top:4px;margin-bottom:18px'>37 case studies in sustainability & social innovation</p>",
        unsafe_allow_html=True,
    )

# ---------------- filter controls ----------------
f1, f2 = st.columns([3, 2])
with f1:
    search = st.text_input(
        "Search",
        key="search",
        placeholder="Search by title, example, or keyword…",
        label_visibility="collapsed",
    )
with f2:
    category = st.selectbox(
        "Category",
        CATEGORIES,
        key="category",
        label_visibility="collapsed",
    )

filtered = get_filtered(search, category)

# ---------------- main ----------------
if st.session_state.current is None:
    # --- GRID VIEW ---
    st.caption(
        f"Showing **{len(filtered)}** of **{len(PROBLEMS)}** problems"
        + (f" · category: {category}" if category != "All" else "")
    )

    if not filtered:
        st.info("No problems match your search.")
    else:
        cols_per_row = 3
        for cat in CATEGORIES[1:]:
            group = [p for p in filtered if p["category"] == cat]
            if not group:
                continue
            st.markdown(
                f"""<div class="section-head" style="{cat_vars(cat)}">
<span class="section-title">{cat}</span>
<span class="section-count">{len(group)} {'problem' if len(group) == 1 else 'problems'}</span></div>""",
                unsafe_allow_html=True,
            )
            for row_start in range(0, len(group), cols_per_row):
                cols = st.columns(cols_per_row, gap="small")
                for ci, p in enumerate(group[row_start : row_start + cols_per_row]):
                    with cols[ci]:
                        st.image(str(CARDS_DIR / f"{p['num']}.webp"), use_container_width=True)
                        st.markdown(
                            f"""<div class="card-meta" style="{cat_vars(p['category'])}">
<div class="card-example">{p['example']}</div>
<div class="card-category">{p['category']}</div></div>""",
                            unsafe_allow_html=True,
                        )
                        if st.button("Read  →", key=f"open_{p['num']}", use_container_width=True):
                            open_problem(p["num"])
                            st.rerun()

else:
    # --- DETAIL VIEW ---
    num = st.session_state.current
    p = next((x for x in PROBLEMS if x["num"] == num), None)
    if p is None:
        close_problem()
        st.rerun()

    # Figure out prev/next within current filter context
    idx_in_filter = next((i for i, x in enumerate(filtered) if x["num"] == num), -1)
    if idx_in_filter == -1:
        # current problem no longer matches filter; nav the full list instead
        list_ctx = ORDERED
        idx_in_list = next((i for i, x in enumerate(list_ctx) if x["num"] == num), 0)
    else:
        list_ctx = filtered
        idx_in_list = idx_in_filter

    prev_p = list_ctx[idx_in_list - 1] if idx_in_list > 0 else None
    next_p = list_ctx[idx_in_list + 1] if idx_in_list < len(list_ctx) - 1 else None

    nav_back, nav_prev, nav_count, nav_next = st.columns([1.2, 2, 1, 2])
    with nav_back:
        if st.button("← Back to grid", use_container_width=True):
            close_problem()
            st.rerun()
    with nav_prev:
        if prev_p:
            if st.button(f"◂  № {prev_p['num']} {prev_p['title']}", key="prev", use_container_width=True):
                open_problem(prev_p["num"])
                st.rerun()
        else:
            st.button("◂", disabled=True, use_container_width=True, key="prev_disabled")
    with nav_count:
        st.markdown(
            f"<div style='text-align:center;color:#52606d;font-size:13px;padding-top:8px'>{idx_in_list + 1} / {len(list_ctx)}</div>",
            unsafe_allow_html=True,
        )
    with nav_next:
        if next_p:
            if st.button(f"№ {next_p['num']} {next_p['title']}  ▸", key="next", use_container_width=True):
                open_problem(next_p["num"])
                st.rerun()
        else:
            st.button("▸", disabled=True, use_container_width=True, key="next_disabled")

    st.markdown("<hr style='margin:16px 0 8px;border-color:#e4e7eb'>", unsafe_allow_html=True)

    cv = cat_vars(p["category"])
    img_col, head_col = st.columns([1, 5])
    with img_col:
        st.image(str(CARDS_DIR / f"{p['num']}.webp"), use_container_width=True)
    head_col.markdown(
        f"""
<div class="detail-header" style="{cv};background:var(--cat-bg);border:1px solid var(--cat-accent);border-radius:12px;padding:18px 20px">
  <div class="detail-num">№ {p['num']}</div>
  <div class="detail-title">{p['title']}</div>
  <span class="detail-cat">{p['category']}</span>
</div>
<div style="{cv}">
<div class="detail-example-label">Example</div>
<div class="detail-example-val">{p['example']}</div>
</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="detail-body">', unsafe_allow_html=True)
    st.markdown(markdown_body(p["body"]))
    st.markdown("</div>", unsafe_allow_html=True)
