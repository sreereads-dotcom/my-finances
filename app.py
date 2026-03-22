import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ── PAGE CONFIG ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="My Finance Tracker",
    page_icon="₹",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CUSTOM CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.block-container { padding: 1rem 1.5rem 2rem; max-width: 900px; }

.metric-card {
    background: #17171c;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 8px;
}
.metric-label { font-size: 11px; color: #777; text-transform: uppercase; letter-spacing: .06em; margin-bottom: 4px; }
.metric-value { font-size: 22px; font-weight: 600; font-family: 'DM Mono', monospace; }

.tally-box {
    background: #17171c;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}
.tally-row { display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 14px; }
.tally-divider { border: none; border-top: 1px solid rgba(255,255,255,0.08); margin: 8px 0; }

.group-header {
    background: #1f1f26;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 4px 0;
    font-weight: 600;
    font-size: 14px;
}
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 99px;
    font-size: 11px;
    font-weight: 600;
}
.badge-done    { background: rgba(31,217,122,.15); color: #1fd97a; }
.badge-pending { background: rgba(245,166,35,.15); color: #f5a623; }
.badge-overdue { background: rgba(240,80,80,.15);  color: #f05050; }
.badge-savings { background: rgba(91,156,246,.15); color: #5b9cf6; }
.badge-expense { background: rgba(240,80,80,.15);  color: #f05050; }

.sec-title {
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: .07em;
    padding: 8px 0 4px;
}
div[data-testid="stMetric"] {
    background: #17171c;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 12px 16px;
}
.stButton > button {
    border-radius: 8px;
    font-weight: 500;
    font-family: 'DM Sans', sans-serif;
}
</style>
""", unsafe_allow_html=True)

# ── GROUP CONFIG ───────────────────────────────────────────────────────
GROUPS = [
    {"name": "Rent",          "type": "expense",  "color": "#a78bfa"},
    {"name": "Loan / EMI",    "type": "savings",  "color": "#5b9cf6"},
    {"name": "KSFE",          "type": "savings",  "color": "#2dd4bf"},
    {"name": "Credit Card",   "type": "expense",  "color": "#f472b6"},
    {"name": "Investment",    "type": "savings",  "color": "#22c97a"},
    {"name": "RD / Personal", "type": "savings",  "color": "#60a5fa"},
    {"name": "Other",         "type": "expense",  "color": "#6b7280"},
]
GMAP = {g["name"]: g for g in GROUPS}
GROUP_NAMES = [g["name"] for g in GROUPS]
SAV_GROUPS = [g["name"] for g in GROUPS if g["type"] == "savings"]
EXP_GROUPS = [g["name"] for g in GROUPS if g["type"] == "expense"]

# ── DEFAULT DATA ───────────────────────────────────────────────────────
def default_dues():
    return [
        {"id": 1,  "name": "Rent (main)",      "amt": 13000, "group": "Rent",          "note": "",              "recur": True,  "status": "pending"},
        {"id": 2,  "name": "Rent (2nd)",        "amt": 6750,  "group": "Rent",          "note": "5750 + 1000",   "recur": True,  "status": "pending"},
        {"id": 3,  "name": "SBI Loan",          "amt": 34800, "group": "Loan / EMI",    "note": "",              "recur": True,  "status": "pending"},
        {"id": 4,  "name": "KSFE 1",            "amt": 6400,  "group": "KSFE",          "note": "",              "recur": True,  "status": "pending"},
        {"id": 5,  "name": "KSFE 2",            "amt": 13812, "group": "KSFE",          "note": "",              "recur": True,  "status": "pending"},
        {"id": 6,  "name": "KSFE 3",            "amt": 7983,  "group": "KSFE",          "note": "",              "recur": True,  "status": "pending"},
        {"id": 7,  "name": "School Van",        "amt": 2000,  "group": "Other",         "note": "",              "recur": True,  "status": "pending"},
        {"id": 8,  "name": "SIP",               "amt": 10000, "group": "Investment",    "note": "",              "recur": True,  "status": "pending"},
        {"id": 9,  "name": "Prabeena RD",       "amt": 1000,  "group": "RD / Personal", "note": "RD payment",   "recur": True,  "status": "pending"},
        {"id": 10, "name": "Ranganswami RD",    "amt": 1000,  "group": "RD / Personal", "note": "RD payment",   "recur": True,  "status": "pending"},
        {"id": 11, "name": "SBI Credit Card",   "amt": 7254,  "group": "Credit Card",   "note": "",              "recur": True,  "status": "pending"},
        {"id": 12, "name": "AU Credit Card",    "amt": 359,   "group": "Credit Card",   "note": "",              "recur": True,  "status": "pending"},
        {"id": 13, "name": "ICICI Card 1",      "amt": 3355,  "group": "Credit Card",   "note": "",              "recur": True,  "status": "pending"},
        {"id": 14, "name": "ICICI Card 2",      "amt": 0,     "group": "Credit Card",   "note": "Update amount", "recur": True,  "status": "pending"},
        {"id": 15, "name": "Achan",             "amt": 3000,  "group": "Other",         "note": "",              "recur": True,  "status": "done"},
        {"id": 16, "name": "Amma",              "amt": 2500,  "group": "Other",         "note": "",              "recur": True,  "status": "done"},
        {"id": 17, "name": "GVR",               "amt": 3000,  "group": "Other",         "note": "",              "recur": True,  "status": "done"},
    ]

def default_income():
    return [{"id": 1, "name": "Salary", "amt": 0}]

# ── SESSION STATE ──────────────────────────────────────────────────────
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

if "months_data" not in st.session_state:
    st.session_state.months_data = {
        "Apr 2026": {"income": default_income(), "dues": default_dues()}
    }
if "cur_month" not in st.session_state:
    st.session_state.cur_month = "Apr 2026"
if "next_id" not in st.session_state:
    st.session_state.next_id = 100
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Overview"

def get_id():
    st.session_state.next_id += 1
    return st.session_state.next_id

def cur_data():
    return st.session_state.months_data[st.session_state.cur_month]

def cur_dues():
    return cur_data()["dues"]

def cur_income():
    return cur_data()["income"]

def fmt(n):
    return f"₹{int(round(n)):,}"

def calcs():
    inc      = sum(i["amt"] for i in cur_income())
    all_dues = cur_dues()
    sav      = sum(d["amt"] for d in all_dues if d["group"] in SAV_GROUPS)
    exp      = sum(d["amt"] for d in all_dues if d["group"] in EXP_GROUPS)
    paid     = sum(d["amt"] for d in all_dues if d["status"] == "done")
    pend     = sum(d["amt"] for d in all_dues if d["status"] == "pending")
    over     = sum(d["amt"] for d in all_dues if d["status"] == "overdue")
    return {"inc": inc, "sav": sav, "exp": exp,
            "balance": inc - sav - exp,
            "paid": paid, "pend": pend, "over": over,
            "total": sav + exp}

# ── HEADER ─────────────────────────────────────────────────────────────
col_title, col_month = st.columns([2, 2])
with col_title:
    st.markdown("## ₹ My Finance Tracker")
with col_month:
    month_list = list(st.session_state.months_data.keys())
    sel = st.selectbox("Month", month_list,
                       index=month_list.index(st.session_state.cur_month),
                       label_visibility="collapsed")
    if sel != st.session_state.cur_month:
        st.session_state.cur_month = sel
        st.rerun()

# new month button
with st.expander("➕ Create next month"):
    mon, yr = st.session_state.cur_month.split(" ")
    ni = MONTHS.index(mon) + 1
    ny = int(yr)
    if ni > 11:
        ni = 0
        ny += 1
    next_key = f"{MONTHS[ni]} {ny}"
    st.write(f"This will create **{next_key}** with all recurring items.")
    if st.button(f"Create {next_key}"):
        if next_key not in st.session_state.months_data:
            rec = [dict(d, id=get_id(), status="pending")
                   for d in cur_dues() if d["recur"]]
            inc = [dict(i, id=get_id()) for i in cur_income()]
            st.session_state.months_data = {
                next_key: {"income": inc, "dues": rec},
                **st.session_state.months_data
            }
            st.session_state.cur_month = next_key
            st.success(f"{next_key} created!")
            st.rerun()
        else:
            st.warning("Already exists.")

st.divider()

# ── TABS ───────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📋 Dues", "➕ Add Item", "📈 Analysis"])

# ══════════════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ══════════════════════════════════════════════════════════════════════
with tab1:
    c = calcs()

    # ── INCOME ──
    st.markdown("### 💰 Income")
    inc_items = cur_income()
    for i, item in enumerate(inc_items):
        col1, col2, col3 = st.columns([3, 2, 1])
        with col1:
            st.write(f"**{item['name']}**")
        with col2:
            new_amt = st.number_input("Amount", value=item["amt"], min_value=0,
                                      key=f"inc_{item['id']}", label_visibility="collapsed")
            if new_amt != item["amt"]:
                st.session_state.months_data[st.session_state.cur_month]["income"][i]["amt"] = new_amt
                st.rerun()
        with col3:
            if st.button("🗑", key=f"delinc_{item['id']}"):
                st.session_state.months_data[st.session_state.cur_month]["income"].pop(i)
                st.rerun()

    # add income source
    with st.expander("+ Add income source"):
        ci1, ci2, ci3 = st.columns([3, 2, 1])
        with ci1:
            new_inc_name = st.text_input("Source name", key="new_inc_name", placeholder="e.g. Bonus, Rental")
        with ci2:
            new_inc_amt = st.number_input("Amount", min_value=0, key="new_inc_amt", value=0)
        with ci3:
            st.write("")
            if st.button("Add", key="add_inc_btn"):
                if new_inc_name:
                    cur_income().append({"id": get_id(), "name": new_inc_name, "amt": new_inc_amt})
                    st.rerun()

    st.divider()

    # ── TALLY ──
    c = calcs()
    st.markdown("### 🧾 Monthly Tally")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Income", fmt(c["inc"]), delta=None)
    with m2:
        st.metric("Savings", fmt(c["sav"]))
    with m3:
        st.metric("Expenses", fmt(c["exp"]))
    with m4:
        bal_delta = "✅ Positive" if c["balance"] >= 0 else "⚠️ Shortfall"
        st.metric("Balance", fmt(c["balance"]), delta=bal_delta,
                  delta_color="normal" if c["balance"] >= 0 else "inverse")

    st.divider()

    # ── PAYMENT STATUS ──
    st.markdown("### 💳 Payment Status")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.metric("Paid ✅", fmt(c["paid"]))
    with p2:
        st.metric("Pending ⏳", fmt(c["pend"]))
    with p3:
        st.metric("Overdue 🔴", fmt(c["over"]))

    all_dues = cur_dues()
    done_count = sum(1 for d in all_dues if d["status"] == "done")
    total_count = len(all_dues)
    pct = int(done_count / total_count * 100) if total_count > 0 else 0
    st.progress(pct / 100, text=f"{pct}% paid ({done_count}/{total_count} items)")

    st.divider()

    # ── ALLOCATION BARS ──
    if c["inc"] > 0:
        st.markdown("### 📊 Income Allocation")
        sav_pct = min(100, int(c["sav"] / c["inc"] * 100))
        exp_pct = min(100, int(c["exp"] / c["inc"] * 100))
        st.write(f"**Savings** — {fmt(c['sav'])} ({sav_pct}% of income)")
        st.progress(sav_pct / 100)
        st.write(f"**Expenses** — {fmt(c['exp'])} ({exp_pct}% of income)")
        st.progress(exp_pct / 100)

    # ── QUICK ACTIONS ──
    st.divider()
    qa1, qa2 = st.columns(2)
    with qa1:
        if st.button("✅ Mark all as Paid", use_container_width=True):
            for d in cur_dues():
                d["status"] = "done"
            st.rerun()
    with qa2:
        if st.button("↺ Reset all to Pending", use_container_width=True):
            for d in cur_dues():
                d["status"] = "pending"
            st.rerun()

# ══════════════════════════════════════════════════════════════════════
# TAB 2 — DUES
# ══════════════════════════════════════════════════════════════════════
with tab2:
    all_dues = cur_dues()

    # filter
    filter_col1, filter_col2 = st.columns([2, 2])
    with filter_col1:
        filter_type = st.selectbox("Filter by type", ["All", "Savings", "Expenses"], key="filter_type")
    with filter_col2:
        filter_status = st.selectbox("Filter by status", ["All", "Pending", "Done", "Overdue"], key="filter_status")

    STATUS_CYCLE = {"pending": "done", "done": "overdue", "overdue": "pending"}
    STATUS_EMOJI = {"pending": "⏳ Pending", "done": "✅ Paid", "overdue": "🔴 Overdue"}
    STATUS_NEXT  = {"pending": "Mark Paid", "done": "Mark Overdue", "overdue": "Mark Pending"}

    for section_type, section_label, section_color in [
        ("savings", "💙 Savings & Investments", "#5b9cf6"),
        ("expense", "🔴 Expenses", "#f05050")
    ]:
        if filter_type != "All" and filter_type.lower() != section_type and not (filter_type == "Savings" and section_type == "savings") and not (filter_type == "Expenses" and section_type == "expense"):
            continue

        section_groups = [g["name"] for g in GROUPS if g["type"] == section_type]
        section_dues = [d for d in all_dues if d["group"] in section_groups]

        if filter_status != "All":
            section_dues_filtered = [d for d in section_dues if d["status"] == filter_status.lower()]
        else:
            section_dues_filtered = section_dues

        if not section_dues_filtered:
            continue

        section_total = sum(d["amt"] for d in section_dues)
        st.markdown(f"### {section_label} — {fmt(section_total)}")

        for g in GROUPS:
            if g["type"] != section_type:
                continue
            group_dues = [d for d in section_dues_filtered if d["group"] == g["name"]]
            if not group_dues:
                continue

            g_total = sum(d["amt"] for d in group_dues)
            done_c  = sum(1 for d in group_dues if d["status"] == "done")
            all_c   = sum(1 for d in all_dues if d["group"] == g["name"])

            with st.expander(f"**{g['name']}** — {fmt(g_total)} &nbsp; ({done_c}/{all_c} paid)", expanded=True):
                for idx, due in enumerate(group_dues):
                    real_idx = next(i for i, d in enumerate(all_dues) if d["id"] == due["id"])
                    c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                    with c1:
                        st.write(f"**{due['name']}**")
                        if due["note"]:
                            st.caption(due["note"])
                    with c2:
                        new_amt = st.number_input("₹", value=due["amt"], min_value=0,
                                                  key=f"amt_{due['id']}", label_visibility="collapsed")
                        if new_amt != due["amt"]:
                            st.session_state.months_data[st.session_state.cur_month]["dues"][real_idx]["amt"] = new_amt
                            st.rerun()
                    with c3:
                        status_label = STATUS_EMOJI[due["status"]]
                        if st.button(status_label, key=f"st_{due['id']}", use_container_width=True):
                            new_status = STATUS_CYCLE[due["status"]]
                            st.session_state.months_data[st.session_state.cur_month]["dues"][real_idx]["status"] = new_status
                            st.rerun()
                    with c4:
                        if st.button("🗑", key=f"del_{due['id']}"):
                            st.session_state.months_data[st.session_state.cur_month]["dues"].pop(real_idx)
                            st.rerun()

        st.divider()

# ══════════════════════════════════════════════════════════════════════
# TAB 3 — ADD ITEM
# ══════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### ➕ Add New Due Item")
    a1, a2 = st.columns(2)
    with a1:
        new_name  = st.text_input("Name", placeholder="e.g. KSFE 4, New Loan")
        new_group = st.selectbox("Group", GROUP_NAMES)
        new_recur = st.checkbox("Monthly recurring", value=True)
    with a2:
        new_amt   = st.number_input("Amount (₹)", min_value=0, value=0)
        new_note  = st.text_input("Note (optional)", placeholder="e.g. 5750 + 1000")
        new_status = st.selectbox("Initial status", ["pending", "done", "overdue"])

    grp_type = GMAP[new_group]["type"]
    st.info(f"This will be categorised as **{grp_type.upper()}**")

    if st.button("✅ Add Item", use_container_width=True, type="primary"):
        if new_name:
            cur_dues().append({
                "id": get_id(), "name": new_name, "amt": new_amt,
                "group": new_group, "note": new_note,
                "recur": new_recur, "status": new_status
            })
            st.success(f"'{new_name}' added to {new_group}!")
            st.rerun()
        else:
            st.error("Please enter a name.")

    st.divider()
    st.markdown("### 🔁 Recurring Items (auto-carries to next month)")
    rec_items = [d for d in cur_dues() if d["recur"]]
    if rec_items:
        df = pd.DataFrame([{
            "Name": d["name"],
            "Group": d["group"],
            "Type": GMAP[d["group"]]["type"].upper(),
            "Amount": fmt(d["amt"])
        } for d in rec_items])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No recurring items yet.")

# ══════════════════════════════════════════════════════════════════════
# TAB 4 — ANALYSIS
# ══════════════════════════════════════════════════════════════════════
with tab4:
    c = calcs()
    all_dues = cur_dues()

    st.markdown("### 📈 Analysis")

    # ── DONUT CHART — Income split ──
    if c["inc"] > 0:
        col_d, col_i = st.columns([1, 1])
        with col_d:
            fig_donut = go.Figure(data=[go.Pie(
                labels=["Savings", "Expenses", "Balance"],
                values=[c["sav"], c["exp"], max(0, c["balance"])],
                hole=0.65,
                marker_colors=["#5b9cf6", "#f05050", "#1fd97a"],
                textinfo="label+percent",
                hovertemplate="%{label}: ₹%{value:,}<extra></extra>"
            )])
            fig_donut.update_layout(
                title="Income Split",
                showlegend=False,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#efefef",
                height=320,
                margin=dict(t=40, b=0, l=0, r=0)
            )
            st.plotly_chart(fig_donut, use_container_width=True)

        with col_i:
            st.markdown("#### Tally")
            st.markdown(f"| | |")
            st.markdown(f"|---|---|")
            st.markdown(f"| 💰 Income | **{fmt(c['inc'])}** |")
            st.markdown(f"| 💙 Savings | **{fmt(c['sav'])}** |")
            st.markdown(f"| 🔴 Expenses | **{fmt(c['exp'])}** |")
            st.markdown(f"| **Balance** | **{fmt(c['balance'])}** |")
            st.markdown(f"| ✅ Paid | **{fmt(c['paid'])}** |")
            st.markdown(f"| ⏳ Pending | **{fmt(c['pend'])}** |")

    # ── BAR CHART — Group wise ──
    group_data = []
    for g in GROUPS:
        items = [d for d in all_dues if d["group"] == g["name"]]
        if not items:
            continue
        total = sum(d["amt"] for d in items)
        paid  = sum(d["amt"] for d in items if d["status"] == "done")
        pend  = sum(d["amt"] for d in items if d["status"] == "pending")
        over  = sum(d["amt"] for d in items if d["status"] == "overdue")
        group_data.append({
            "Group": g["name"], "Type": g["type"],
            "Total": total, "Paid": paid,
            "Pending": pend, "Overdue": over, "Color": g["color"]
        })

    if group_data:
        df_g = pd.DataFrame(group_data)
        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(name="Paid",    x=df_g["Group"], y=df_g["Paid"],    marker_color="#1fd97a", text=df_g["Paid"].apply(lambda x: fmt(x) if x > 0 else ""), textposition="inside"))
        fig_bar.add_trace(go.Bar(name="Pending", x=df_g["Group"], y=df_g["Pending"], marker_color="#f5a623", text=df_g["Pending"].apply(lambda x: fmt(x) if x > 0 else ""), textposition="inside"))
        fig_bar.add_trace(go.Bar(name="Overdue", x=df_g["Group"], y=df_g["Overdue"], marker_color="#f05050", text=df_g["Overdue"].apply(lambda x: fmt(x) if x > 0 else ""), textposition="inside"))
        fig_bar.update_layout(
            barmode="stack", title="Payment Status by Group",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#efefef", height=380,
            xaxis=dict(gridcolor="rgba(255,255,255,.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,.05)", tickprefix="₹"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            margin=dict(t=60, b=0)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # ── PROGRESS BARS ──
    st.markdown("### Payment Progress by Group")
    for g in GROUPS:
        items = [d for d in all_dues if d["group"] == g["name"]]
        if not items:
            continue
        n    = len(items)
        done = sum(1 for d in items if d["status"] == "done")
        pct  = done / n if n > 0 else 0
        total= sum(d["amt"] for d in items)
        gtype= GMAP[g["name"]]["type"].upper()
        st.write(f"**{g['name']}** `{gtype}` — {done}/{n} paid · {fmt(total)}")
        st.progress(pct)

    # ── INSIGHTS ──
    st.divider()
    st.markdown("### 💡 Insights")
    done_c = sum(1 for d in all_dues if d["status"] == "done")
    total_c = len(all_dues)
    pct_done = int(done_c / total_c * 100) if total_c > 0 else 0

    if pct_done == 100:
        st.success("🎉 All dues cleared! Excellent financial discipline this month.")
    elif pct_done >= 50:
        st.warning(f"⏳ {pct_done}% dues paid ({done_c}/{total_c}). Keep going!")
    else:
        st.error(f"🔴 Only {pct_done}% dues paid. {total_c - done_c} items still pending.")

    if c["inc"] > 0:
        sav_pct = int(c["sav"] / c["inc"] * 100)
        exp_pct = int(c["exp"] / c["inc"] * 100)
        st.info(f"💙 {sav_pct}% of income going to savings ({fmt(c['sav'])})")
        st.info(f"🔴 {exp_pct}% of income going to expenses ({fmt(c['exp'])})")
        if c["balance"] >= 0:
            st.success(f"✅ {fmt(c['balance'])} left after all dues — positive balance!")
        else:
            st.error(f"⚠️ Shortfall of {fmt(abs(c['balance']))} — dues exceed income!")
    else:
        st.warning("💰 Income not set. Go to Overview tab and enter your salary.")

    overdue = [d for d in all_dues if d["status"] == "overdue"]
    if overdue:
        names = ", ".join(d["name"] for d in overdue)
        st.error(f"🔴 Overdue items: {names} — Pay immediately!")

    zero_amt = [d for d in all_dues if d["amt"] == 0 and d["status"] != "done"]
    if zero_amt:
        names = ", ".join(d["name"] for d in zero_amt)
        st.warning(f"⚠️ Items with ₹0 amount: {names} — Update when bill arrives.")

    top_pend = sorted([d for d in all_dues if d["status"] != "done"], key=lambda x: -x["amt"])
    if top_pend:
        st.info(f"💜 Largest pending: **{top_pend[0]['name']}** — {fmt(top_pend[0]['amt'])}")

