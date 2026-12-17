import json
from datetime import date
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Balance — Problem Explorer",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"About": "Balance: sustainability problem and solution cards."},
)

DATA_PATH = Path(__file__).parent / "data.json"
PROBLEMS = json.loads(DATA_PATH.read_text(encoding="utf-8"))
ROOT = Path(__file__).parent
CARDS_DIR = ROOT / "cards"  # card artwork: NN.webp per problem, solutions/<id>.webp per solution
SOLUTIONS = json.loads((ROOT / "solutions.json").read_text(encoding="utf-8"))
SOL_BY = {s["id"]: s for s in SOLUTIONS}
PROB_BY = {p["num"]: p for p in PROBLEMS}
IMPACT_LEVELS = sorted({s["impact"] for s in SOLUTIONS})
SOL_VARS = "--cat-bg:#e8f6ee;--cat-accent:#a6dcbf;--cat-ink:#1f6e4a"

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
            hay = (p["title"] + " " + p["description"] + " " + p["example"] + " " + p["body"] + " " + p["category"]).lower()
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
if "basket" not in st.session_state:
    # The Balance Board: problem num -> list of attached solution ids (kept for this session)
    st.session_state.basket = {}
basket = st.session_state.basket
for _k in ("st_problem", "st_unit", "st_current", "st_unused"):
    # re-assigning keeps the problem statement when its inputs are off screen in other views
    st.session_state[_k] = st.session_state.get(_k, "")
for _k in [k for k in st.session_state if isinstance(k, str) and k.startswith(("why_", "soldesc_", "solrisk_"))]:
    # same for the notes written on the Balance Board
    st.session_state[_k] = st.session_state[_k]


def open_problem(num: str):
    st.session_state.current = num
    st.query_params["p"] = num


def close_problem():
    st.session_state.current = None
    if "p" in st.query_params:
        del st.query_params["p"]


def board_pdf(ss: dict) -> bytes:
    """The Balance Board as a PDF: statement, problem cards, attached solution cards and notes."""
    from fpdf import FPDF

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(True, margin=15)
    pdf.set_margins(15, 15, 15)
    fonts = ROOT / "assets" / "fonts"
    pdf.add_font("Noto", "", str(fonts / "NotoSans-Regular.ttf"))
    pdf.add_font("Noto", "B", str(fonts / "NotoSans-Bold.ttf"))
    pdf.add_page()
    full = pdf.epw

    def text(txt, size=10, bold=False, color=(31, 41, 51), x=None, w=None):
        pdf.set_font("Noto", "B" if bold else "", size)
        pdf.set_text_color(*color)
        if x is not None:
            pdf.set_x(x)
        pdf.multi_cell(w or (full - (pdf.get_x() - pdf.l_margin)), size * 0.48, txt, align="L", new_x="LMARGIN", new_y="NEXT")

    def card(img, img_w, lines):
        """A card image on the left with text lines on the right, kept together on one page where it fits."""
        img_h = img_w * 1108 / 800
        if pdf.get_y() + img_h > pdf.h - 15:
            pdf.add_page()
        top, page = pdf.get_y(), pdf.page
        pdf.image(str(img), x=pdf.l_margin, y=top, w=img_w)
        x = pdf.l_margin + img_w + 5
        for txt, size, bold, color in lines:
            if txt:
                text(txt, size, bold, color, x=x, w=full - img_w - 5)
        if pdf.page == page:
            pdf.set_y(max(pdf.get_y(), top + img_h))
        pdf.ln(4)

    n_sol = sum(len(v) for v in basket.values())
    p_imp = sum(PROB_BY[n]["impact"] for n in basket)
    s_imp = sum(SOL_BY[i]["impact"] for v in basket.values() for i in v)
    text("Balance Board", 20, True)
    text(
        f"{date.today():%d %B %Y} · {len(basket)} problem cards (impact {p_imp}) · {n_sol} solution cards (impact {s_imp})",
        9, color=(82, 96, 109),
    )
    pdf.ln(4)
    grey, ink, green = (82, 96, 109), (31, 41, 51), (31, 110, 74)
    fields = [("Problem statement", "st_problem"), ("Unit of satisfaction", "st_unit"),
              ("Current answer", "st_current"), ("Unused alternative", "st_unused")]
    for label, key in fields:
        if ss.get(key, "").strip():
            text(label, 8, True, grey)
            text(ss[key].strip(), 10)
            pdf.ln(1.5)
    for num, sols in basket.items():
        p = PROB_BY[num]
        pdf.ln(3)
        pdf.set_draw_color(203, 210, 217)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + full, pdf.get_y())
        pdf.ln(4)
        why = ss.get(f"why_{num}", "").strip()
        card(CARDS_DIR / f"{num}.webp", 30, [
            (f"PROBLEM CARD {num} · {p['category'].upper()} · IMPACT {p['impact']}", 7.5, True, grey),
            (p["title"], 13, True, ink),
            (p["description"], 9.5, False, grey),
            (f"Example: {p['example']}", 9.5, False, grey),
            ("Reason for selecting" if why else "", 8, True, grey),
            (why, 10, False, ink),
        ])
        if not sols:
            text("No solution cards attached.", 9.5, color=grey)
        for sid in sols:
            s = SOL_BY[sid]
            desc = ss.get(f"soldesc_{num}_{sid}", "").strip()
            risk = ss.get(f"solrisk_{num}_{sid}", "").strip()
            card(CARDS_DIR / "solutions" / f"{sid}.webp", 22, [
                (f"SOLUTION CARD · IMPACT {s['impact']}", 7.5, True, green),
                (s["title"], 12, True, ink),
                (s["description"], 9.5, False, grey),
                ("Solution description" if desc else "", 8, True, grey),
                (desc, 10, False, ink),
                ("New problems this solution might create" if risk else "", 8, True, grey),
                (risk, 10, False, ink),
            ])
    from PIL import Image

    logos = ROOT / "assets" / "affiliations.webp"
    with Image.open(logos) as im:
        logo_w = full * 0.62
        logo_h = logo_w * im.height / im.width
    if pdf.get_y() + logo_h + 6 > pdf.h - 15:
        pdf.add_page()
    pdf.image(str(logos), x=pdf.l_margin + (full - logo_w) / 2, y=pdf.get_y() + 6, w=logo_w)
    return bytes(pdf.output())


def toggle_basket(num: str):
    if num in basket:
        del basket[num]
    else:
        basket[num] = []


def basket_button(num: str, key: str):
    label = "✓ On board" if num in basket else "+ Add to board"
    if st.button(label, key=key, width="stretch"):
        toggle_basket(num)
        st.rerun()


def section_head(title: str, count: int, noun: str, style: str):
    st.markdown(
        f"""<div class="section-head" style="{style}">
<span class="section-title">{title}</span>
<span class="section-count">{count} {noun if count == 1 else noun + 's'}</span></div>""",
        unsafe_allow_html=True,
    )


# ---------------- header ----------------
logo_col, _ = st.columns([1, 5])
logo_col.image(str(ROOT / "assets" / "balance-logo.png"), width=150)
st.markdown(
    "<p style='color:#52606d;margin-top:0;margin-bottom:10px'>Problem <b style='color:#1f6e4a'>Explorer</b>"
    " · sustainability problem and solution cards</p>",
    unsafe_allow_html=True,
)

VIEWS = ["Balance Board", "Problem cards", "Solution cards", "Buy Balance"]
if "goto_view" in st.session_state:
    st.session_state.view = st.session_state.pop("goto_view")
view = st.radio(
    "View",
    VIEWS,
    key="view",
    horizontal=True,
    label_visibility="collapsed",
    format_func=lambda v: f"{v} ({len(basket)})" if v == "Balance Board" else v,
)

# ---------------- filter controls ----------------
if view == "Problem cards":
    f1, f2 = st.columns([3, 2])
    with f1:
        search = st.text_input(
            "Search", key="search", placeholder="Search by title, description, or keyword…", label_visibility="collapsed"
        )
    with f2:
        category = st.selectbox("Category", CATEGORIES, key="category", label_visibility="collapsed")
else:
    search, category = st.session_state.search, st.session_state.category

filtered = get_filtered(search, category)

# ---------------- main ----------------
if view == "Solution cards" and st.session_state.get("sol_current") in SOL_BY:
    # --- SOLUTION DETAIL ---
    s = SOL_BY[st.session_state.sol_current]
    if st.button("← Back to solution cards"):
        st.session_state.sol_current = None
        st.rerun()
    img_col, head_col = st.columns([1, 5])
    img_col.image(str(CARDS_DIR / "solutions" / f"{s['id']}.webp"), width="stretch")
    head_col.markdown(
        f"""
<div class="detail-header" style="{SOL_VARS};background:var(--cat-bg);border:1px solid var(--cat-accent);border-radius:12px;padding:18px 20px">
  <div class="detail-num">SOLUTION CARD · IMPACT {s['impact']} · NO. {s['no']}</div>
  <div class="detail-title">{s['title']}</div>
  <div style="color:#52606d">{s['description']}</div>
</div>
<div style="{SOL_VARS}">
<div class="detail-example-label">Example</div>
<div class="detail-example-val">{s.get('example', '')}</div>
</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(markdown_body(s.get("body", "")))
    if s.get("sources"):
        st.markdown("## Sources\n" + "\n".join(f"1. [{x['title']}]({x['url']})" for x in s["sources"]))

elif view == "Solution cards":
    q = st.text_input("Search solutions", placeholder="Search solution cards…", label_visibility="collapsed").lower().strip()
    sols = [
        s for s in SOLUTIONS
        if q in (s["title"] + " " + s["description"] + " " + s.get("example", "") + " " + s.get("body", "")).lower()
    ]
    if not sols:
        st.info("No solution cards match your search.")
    for level in IMPACT_LEVELS:
        group = [s for s in sols if s["impact"] == level]
        if not group:
            continue
        section_head(f"Impact {level}", len(group), "solution", SOL_VARS)
        for row_start in range(0, len(group), 5):
            cols = st.columns(5, gap="small")
            for ci, s in enumerate(group[row_start : row_start + 5]):
                with cols[ci]:
                    st.image(str(CARDS_DIR / "solutions" / f"{s['id']}.webp"), width="stretch")
                    if s.get("body"):
                        st.caption(s["example"])
                        if st.button("Read  →", key=f"sopen_{s['id']}", width="stretch"):
                            st.session_state.sol_current = s["id"]
                            st.rerun()

elif view == "Balance Board":
    st.markdown(
        "<div style='font-size:12px;font-weight:700;letter-spacing:0.08em;color:#1f6e4a'>STEP 1</div>"
        "<h3 style='margin:0 0 6px'>What is the problem statement you are working on?</h3>",
        unsafe_allow_html=True,
    )
    st.text_area(
        "Problem statement",
        key="st_problem",
        height=90,
        placeholder="e.g. People tend to use disposable water bottles for drinking water at train stations and on "
        "trains, despite the availability of RO-purified water dispensers at train stations.",
    )
    s1, s2, s3 = st.columns(3)
    s1.text_area("Unit of satisfaction", key="st_unit", height=80, placeholder="e.g. Safe drinking water throughout a train journey.")
    s2.text_area("Current answer", key="st_current", height=80, placeholder="e.g. A disposable bottle, bought at the station or on board.")
    s3.text_area("Unused alternative", key="st_unused", height=80, placeholder="e.g. RO-purified water dispensers already installed at stations.")
    st.markdown(
        "<div style='font-size:12px;font-weight:700;letter-spacing:0.08em;color:#1f6e4a;margin-top:14px'>"
        "STEP 2 · PICK PROBLEM CARDS AND ATTACH SOLUTION CARDS</div>",
        unsafe_allow_html=True,
    )
    if not basket:
        st.info("No problem cards on the board yet. Choose them in the Problem cards tab, then attach solution cards to each one here.")
    else:
        n_sol = sum(len(v) for v in basket.values())
        p_imp = sum(PROB_BY[n]["impact"] for n in basket)
        s_imp = sum(SOL_BY[i]["impact"] for v in basket.values() for i in v)
        st.caption(
            f"**{len(basket)}** problem cards (impact **{p_imp}**) · **{n_sol}** solution cards attached (impact **{s_imp}**)"
        )
        st.download_button(
            "Download as PDF",
            # the file is built on click, outside the script run, so hand it a copy of the notes
            data=lambda ss={k: v for k, v in st.session_state.items() if isinstance(v, str)}: board_pdf(ss),
            file_name="balance-board.pdf",
            mime="application/pdf",
            key="dl_pdf",
        )
        for num in list(basket):
            p = PROB_BY[num]
            st.markdown("<hr style='margin:10px 0;border-color:#e4e7eb'>", unsafe_allow_html=True)
            img_col, main_col = st.columns([1, 5])
            img_col.image(str(CARDS_DIR / f"{num}.webp"), width="stretch")
            with main_col:
                t_col, r_col = st.columns([5, 1])
                t_col.markdown(f"#### {p['title']}\n{p['description']}  \n*Example: {p['example']}*")
                if r_col.button("Remove", key=f"rm_{num}", width="stretch"):
                    del basket[num]
                    st.rerun()
                st.text_area(
                    "Why did you select this problem card?",
                    key=f"why_{num}",
                    height=70,
                    placeholder="How does this problem show up in your problem statement?",
                )
                chosen = st.multiselect(
                    "Attach solution cards",
                    [s["id"] for s in SOLUTIONS],
                    default=basket[num],
                    format_func=lambda i: f"{SOL_BY[i]['title']} (impact {SOL_BY[i]['impact']})",
                    key=f"sol_{num}",
                    placeholder="Choose solution cards…",
                )
                if chosen != basket[num]:
                    basket[num] = chosen
                    st.rerun()
                for sid in chosen:
                    sc_img, sc_notes = st.columns([1, 5])
                    sc_img.image(str(CARDS_DIR / "solutions" / f"{sid}.webp"), width="stretch")
                    with sc_notes:
                        st.markdown(f"**{SOL_BY[sid]['title']}** · impact {SOL_BY[sid]['impact']}")
                        st.text_area(
                            "Solution description",
                            key=f"soldesc_{num}_{sid}",
                            height=80,
                            placeholder="How would this solution address the problem in your case?",
                        )
                        st.text_area(
                            "New problems this solution might create",
                            key=f"solrisk_{num}_{sid}",
                            height=70,
                            placeholder="What new problems could arise if this solution is adopted?",
                        )
    st.markdown("<hr style='margin:10px 0;border-color:#e4e7eb'>", unsafe_allow_html=True)
    if st.button("+ Add more problem cards", key="add_more", width="stretch"):
        st.session_state.goto_view = "Problem cards"
        st.rerun()

elif view == "Buy Balance":
    b_main, b_side = st.columns([1.15, 1], gap="large")
    with b_main:
        st.markdown(
            """
## Buy Balance
To buy a Balance kit, write to us at [ssi.lab.iitg@gmail.com](mailto:ssi.lab.iitg@gmail.com) with these details:

- Name
- Shipping address (within India)
- Mobile number

### INR 2500
per Balance kit · MRP including shipping
"""
        )
        st.caption("Online payment details will be shared as soon as the kit is ready to be shipped.")
    with b_side:
        st.markdown(
            """
#### Bulk purchase
For orders of more than 50 kits, a 5% discount is offered. Shipping costs are then charged at actual.

#### Training programmes
To book a corporate or educational training programme on how to use Balance, write to
[sharmistha@iitg.ac.in](mailto:sharmistha@iitg.ac.in) or [pankajupadhyay@iitg.ac.in](mailto:pankajupadhyay@iitg.ac.in).

**Training on**

- Utilizing Balance for effective brainstorming in cross-disciplinary corporate teams
- Integrating lifecycle assessment with Balance-based ideation techniques
- Design for sustainability
"""
        )

elif st.session_state.current is None:
    # --- GRID VIEW ---
    st.caption(
        f"Showing **{len(filtered)}** of **{len(PROBLEMS)}** problem cards"
        + (f" · category: {category}" if category != "All" else "")
    )

    if not filtered:
        st.info("No problem cards match your search.")
    else:
        cols_per_row = 4
        for cat in CATEGORIES[1:]:
            group = [p for p in filtered if p["category"] == cat]
            if not group:
                continue
            section_head(cat, len(group), "problem", cat_vars(cat))
            for row_start in range(0, len(group), cols_per_row):
                cols = st.columns(cols_per_row, gap="small")
                for ci, p in enumerate(group[row_start : row_start + cols_per_row]):
                    with cols[ci]:
                        st.image(str(CARDS_DIR / f"{p['num']}.webp"), width="stretch")
                        st.markdown(
                            f"""<div class="card-meta" style="{cat_vars(p['category'])}">
<div class="card-example">{p['example']}</div></div>""",
                            unsafe_allow_html=True,
                        )
                        b1, b2 = st.columns(2)
                        with b1:
                            if st.button("Read  →", key=f"open_{p['num']}", width="stretch"):
                                open_problem(p["num"])
                                st.rerun()
                        with b2:
                            basket_button(p["num"], f"bk_{p['num']}")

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
        if st.button("← Back to grid", width="stretch"):
            close_problem()
            st.rerun()
    with nav_prev:
        if prev_p:
            if st.button(f"◂  № {prev_p['num']} {prev_p['title']}", key="prev", width="stretch"):
                open_problem(prev_p["num"])
                st.rerun()
        else:
            st.button("◂", disabled=True, width="stretch", key="prev_disabled")
    with nav_count:
        st.markdown(
            f"<div style='text-align:center;color:#52606d;font-size:13px;padding-top:8px'>{idx_in_list + 1} / {len(list_ctx)}</div>",
            unsafe_allow_html=True,
        )
    with nav_next:
        if next_p:
            if st.button(f"№ {next_p['num']} {next_p['title']}  ▸", key="next", width="stretch"):
                open_problem(next_p["num"])
                st.rerun()
        else:
            st.button("▸", disabled=True, width="stretch", key="next_disabled")

    st.markdown("<hr style='margin:16px 0 8px;border-color:#e4e7eb'>", unsafe_allow_html=True)
    _, bk_col = st.columns([5, 1])
    with bk_col:
        basket_button(num, "bk_detail")

    cv = cat_vars(p["category"])
    img_col, head_col = st.columns([1, 5])
    with img_col:
        st.image(str(CARDS_DIR / f"{p['num']}.webp"), width="stretch")
    head_col.markdown(
        f"""
<div class="detail-header" style="{cv};background:var(--cat-bg);border:1px solid var(--cat-accent);border-radius:12px;padding:18px 20px">
  <div class="detail-num">PROBLEM CARD {p['num']} · IMPACT {p['impact']}</div>
  <div class="detail-title">{p['title']}</div>
  <div style="color:#52606d;margin-bottom:10px">{p['description']}</div>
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
    if p.get("sources"):
        st.markdown("## Sources")
        st.caption(
            "These sources support the figures checked in the December 2026 fact-check. "
            "Other claims in this case study are not individually sourced."
            if p.get("sources_kind") == "verified"
            else "Background reading on this topic. The figures in this case study are not individually sourced."
        )
        st.markdown("\n".join(f"1. [{x['title']}]({x['url']})" for x in p["sources"]))

# ---------------- affiliations ----------------
st.markdown("<hr style='margin:32px 0 16px;border-color:#e4e7eb'>", unsafe_allow_html=True)
_, aff_col, _ = st.columns([1, 6, 1])
aff_col.image(str(ROOT / "assets" / "affiliations.webp"), width="stretch")
