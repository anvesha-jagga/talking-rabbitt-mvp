"""
Talking Rabbitt — Conversational Analytics MVP
────────────────────────────────────────────────
Run locally:
    export ANTHROPIC_API_KEY="sk-ant-..."
    streamlit run src/app.py

Deploy on Streamlit Cloud:
    Add ANTHROPIC_API_KEY to .streamlit/secrets.toml
    (the app reads from st.secrets with os.environ fallback)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import json, re, os, time
from datetime import datetime

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Talking Rabbitt",
    page_icon="🐇",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── STYLES ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=Space+Mono:ital,wght@0,400;0,700;1,400&display=swap');

:root {
    --bg:       #0D1B2A;
    --surf:     #1B2A3B;
    --surf2:    #162535;
    --accent:   #00C9A7;
    --red:      #FF6B6B;
    --gold:     #FFD166;
    --text:     #E8F4F2;
    --muted:    #8FA8B8;
    --border:   #243447;
}

html, body, [class*="css"] { font-family:'Sora',sans-serif; background:var(--bg)!important; color:var(--text)!important; }
.stApp { background:var(--bg)!important; }
#MainMenu, footer, header { visibility:hidden; }
.block-container { padding-top:0!important; max-width:1180px; }

.navbar {
    display:flex; align-items:center; justify-content:space-between;
    padding:13px 28px; background:var(--surf);
    border-bottom:1px solid var(--border); margin-bottom:28px;
}
.navbar-brand { font-size:20px; font-weight:700; color:var(--text); }
.navbar-brand em { color:var(--accent); font-style:normal; }
.navbar-right { display:flex; align-items:center; gap:12px; }
.nav-tag {
    font-family:'Space Mono',monospace; font-size:9px; font-weight:700;
    letter-spacing:1.5px; background:var(--accent); color:var(--bg);
    padding:3px 10px; border-radius:4px;
}
.nav-status { font-size:11px; color:var(--muted); }

.hero { text-align:center; padding:36px 20px 28px; }
.hero h1 { font-size:40px; font-weight:700; line-height:1.15; margin-bottom:12px; }
.hero h1 em { color:var(--accent); font-style:normal; }
.hero p { font-size:15px; color:var(--muted); max-width:520px; margin:0 auto 24px; line-height:1.65; }

.stat-row { display:flex; gap:12px; flex-wrap:wrap; margin-bottom:22px; }
.stat-card { flex:1; min-width:130px; background:var(--surf); border:1px solid var(--border); border-radius:10px; padding:14px 18px; border-top:3px solid var(--accent); }
.stat-card .v { font-family:'Space Mono',monospace; font-size:24px; font-weight:700; color:var(--accent); }
.stat-card .l { font-size:10px; color:var(--muted); text-transform:uppercase; letter-spacing:.5px; margin-top:3px; }

.sh { display:flex; align-items:center; gap:10px; margin-bottom:14px; padding-bottom:9px; border-bottom:1px solid var(--border); }
.sh h3 { font-size:15px; font-weight:600; margin:0; color:var(--text); }
.sh .badge { font-family:'Space Mono',monospace; font-size:8.5px; padding:2px 8px; border-radius:4px; border:1px solid var(--accent); color:var(--accent); text-transform:uppercase; letter-spacing:1px; }

.chat-wrap { display:flex; flex-direction:column; gap:12px; max-height:400px; overflow-y:auto; padding:2px; scrollbar-width:thin; scrollbar-color:var(--border) transparent; }
.bu { align-self:flex-end; background:var(--accent); color:var(--bg); padding:10px 16px; border-radius:16px 16px 3px 16px; font-size:13.5px; font-weight:600; max-width:78%; line-height:1.45; }
.ba { align-self:flex-start; background:var(--surf2); border:1px solid var(--border); padding:10px 16px; border-radius:3px 16px 16px 16px; font-size:13.5px; max-width:82%; line-height:1.6; }
.ba .meta { font-family:'Space Mono',monospace; font-size:9px; color:var(--muted); margin-top:6px; }

.mm-banner { background:linear-gradient(135deg,#0A3D2E 0%,#162535 100%); border:1px solid var(--accent); border-radius:12px; padding:14px 20px; margin-bottom:20px; display:flex; align-items:center; gap:16px; }
.mm-icon { font-size:28px; }
.mm-text { flex:1; }
.mm-text strong { color:var(--accent); font-size:13px; display:block; margin-bottom:3px; }
.mm-text span { color:var(--muted); font-size:12px; }
.mm-timer { font-family:'Space Mono',monospace; font-size:22px; font-weight:700; color:var(--gold); background:var(--surf); padding:6px 14px; border-radius:8px; border:1px solid var(--border); white-space:nowrap; }

.chips { line-height:2.4; margin-top:4px; }
.chip { display:inline-block; background:var(--surf2); border:1px solid var(--border); border-radius:20px; padding:5px 13px; font-size:12px; color:var(--muted); margin:3px; }

div[data-testid="stTextInput"] input { background:var(--surf)!important; border:1.5px solid var(--border)!important; border-radius:10px!important; color:var(--text)!important; font-family:'Sora',sans-serif!important; font-size:13.5px!important; padding:11px 16px!important; }
div[data-testid="stTextInput"] input:focus { border-color:var(--accent)!important; box-shadow:0 0 0 2px rgba(0,201,167,.12)!important; }
.stButton>button { background:var(--accent)!important; color:var(--bg)!important; border:none!important; border-radius:9px!important; font-family:'Sora',sans-serif!important; font-weight:700!important; font-size:13.5px!important; padding:10px 22px!important; }
.stButton>button:hover { opacity:.85!important; }
[data-testid="stFileUploader"] { background:var(--surf)!important; border:2px dashed var(--border)!important; border-radius:14px!important; padding:20px!important; }

hr { border-color:var(--border)!important; margin:24px 0!important; }
.stSpinner>div { border-top-color:var(--accent)!important; }
[data-testid="stDataFrame"] { border-radius:10px; overflow:hidden; }

.api-warn { background:rgba(255,107,107,.07); border:1px solid rgba(255,107,107,.3); border-radius:10px; padding:10px 16px; margin-bottom:16px; font-size:12.5px; color:var(--muted); }
.api-warn strong { color:var(--red); }
.api-ok { background:rgba(0,201,167,.07); border:1px solid rgba(0,201,167,.25); border-radius:10px; padding:10px 16px; margin-bottom:16px; font-size:12.5px; color:var(--muted); }
.api-ok strong { color:var(--accent); }

.hiw { background:var(--surf); border:1px solid var(--border); border-top:3px solid var(--accent); border-radius:12px; padding:20px 16px; text-align:center; min-height:150px; }
.hiw .icon { font-size:28px; margin-bottom:8px; }
.hiw .title { font-weight:700; font-size:14px; color:var(--text); margin-bottom:5px; }
.hiw .desc { font-size:11.5px; color:var(--muted); line-height:1.55; }
</style>
""", unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════════════════════════
# API KEY  — st.secrets (Streamlit Cloud) → os.environ (local) → empty
# ═════════════════════════════════════════════════════════════════════════════
def get_api_key() -> str:
    try:
        return st.secrets["ANTHROPIC_API_KEY"]
    except Exception:
        return os.environ.get("ANTHROPIC_API_KEY", "")

API_KEY = get_api_key()
HAS_API = bool(API_KEY and API_KEY.startswith("sk-"))
MODEL   = "claude-sonnet-4-20250514"

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in [("messages",[]), ("df",None), ("file_name",None), ("last_ms",None)]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── Navbar ────────────────────────────────────────────────────────────────────
mode_label = "AI MODE" if HAS_API else "DEMO MODE"
mode_color = "#00C9A7" if HAS_API else "#FFD166"
st.markdown(f"""
<div class="navbar">
  <div class="navbar-brand">🐇 Talking <em>Rabbitt</em></div>
  <div class="navbar-right">
    <span class="nav-status">● {"Claude " + MODEL.split("-")[1].capitalize() if HAS_API else "Demo Heuristics"}</span>
    <span class="nav-tag" style="background:{mode_color}">{mode_label}</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════════════════════════
# REAL CLAUDE API CALL  (urllib — no extra deps beyond stdlib)
# ═════════════════════════════════════════════════════════════════════════════
def call_claude(question: str, df: pd.DataFrame) -> tuple:
    """Returns (result_dict, elapsed_seconds). Raises on HTTP error."""
    import urllib.request, urllib.error

    num = df.select_dtypes(include="number").columns.tolist()
    schema = "\n".join(
        f"  {c} ({df[c].dtype}) sample={df[c].dropna().head(3).tolist()}"
        for c in df.columns
    )
    stats      = df[num].describe().round(1).to_string() if num else "none"
    sample_csv = df.head(12).to_csv(index=False)

    system = """You are Talking Rabbitt, an enterprise AI analyst.
Answer business questions about uploaded CSV data precisely and confidently.

Respond ONLY with valid JSON — no markdown, no backticks, no extra text:
{
  "answer":     "1-3 sentences. Highlight the key number with **value** markdown.",
  "insight":    "One additional observation not directly asked.",
  "chart_type": "bar"|"line"|"pie"|"scatter"|"histogram"|null,
  "chart_config": {
    "operation":  "groupby_sum"|"groupby_mean"|"groupby_count"|"raw",
    "group_col":  "<exact column name from dataset>",
    "agg_col":    "<exact column name from dataset>",
    "title":      "<descriptive chart title>",
    "sort_desc":  true|false
  }
}
Rules:
- Column names in chart_config MUST exactly match dataset columns (case-sensitive).
- For pie charts: operation=groupby_sum, chart_type=pie.
- If the question cannot be answered from this data, say so in answer and set chart_type to null."""

    payload = json.dumps({
        "model":    MODEL,
        "max_tokens": 700,
        "system":   system,
        "messages": [{"role":"user","content":
            f"File: {st.session_state.file_name}\nColumns:\n{schema}\n\nStats:\n{stats}\n\nSample rows:\n{sample_csv}\n\nQuestion: {question}"}]
    }).encode()

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "Content-Type":      "application/json",
            "x-api-key":         API_KEY,
            "anthropic-version": "2023-06-01",
        },
        method="POST"
    )

    t0 = time.time()
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode())
    elapsed = time.time() - t0

    text = body["content"][0]["text"].strip()
    text = re.sub(r"^```json\s*","", text)
    text = re.sub(r"```$","", text).strip()
    return json.loads(text), elapsed

# ═════════════════════════════════════════════════════════════════════════════
# DEMO FALLBACK
# ═════════════════════════════════════════════════════════════════════════════
def demo_answer(question: str, df: pd.DataFrame) -> tuple:
    t0  = time.time()
    q   = question.lower()
    num = df.select_dtypes(include="number").columns.tolist()
    cat = df.select_dtypes(include="object").columns.tolist()

    rev_c  = next((c for c in num if any(k in c.lower() for k in ["revenue","sales","amount","total","value","profit"])), num[0] if num else None)
    cat_c  = next((c for c in cat if any(k in c.lower() for k in ["region","product","category","segment","type","area"])), cat[0] if cat else None)
    date_c = next((c for c in df.columns if any(k in c.lower() for k in ["month","quarter","date","year","period"])), None)

    base_cfg = {"operation":"groupby_sum","group_col":cat_c,"agg_col":rev_c,"sort_desc":True}

    if rev_c and cat_c:
        g     = df.groupby(cat_c)[rev_c].sum().sort_values(ascending=False)
        top, tv, total = g.index[0], g.iloc[0], g.sum()

        if any(k in q for k in ["highest","top","best","most","max","largest"]):
            return {"answer":f"**{top}** had the highest {rev_c} at **{tv:,.0f}** ({tv/total*100:.1f}% of total).","insight":f"Top 2 {cat_c}s account for {g.iloc[:2].sum()/total*100:.0f}% of all {rev_c}.","chart_type":"bar","chart_config":{**base_cfg,"title":f"{rev_c} by {cat_c}"}}, time.time()-t0

        if any(k in q for k in ["trend","over time","growth"]) and date_c:
            return {"answer":f"Here's the {rev_c} trend over {date_c}.","insight":"Look for seasonal peaks and quarter-on-quarter momentum.","chart_type":"line","chart_config":{"operation":"groupby_sum","group_col":date_c,"agg_col":rev_c,"title":f"{rev_c} Over {date_c}","sort_desc":False}}, time.time()-t0

        if any(k in q for k in ["breakdown","share","percent","distribution","pie","split"]):
            return {"answer":f"{top} holds the largest share at **{tv/total*100:.1f}%** of {rev_c}.","insight":f"Bottom half of {cat_c}s contribute only {g.iloc[len(g)//2:].sum()/total*100:.0f}%.","chart_type":"pie","chart_config":{**base_cfg,"title":f"{rev_c} Share by {cat_c}"}}, time.time()-t0

        return {"answer":f"Total {rev_c} is **{total:,.0f}** across {df[cat_c].nunique()} {cat_c}s. **{top}** leads at {tv:,.0f}.","insight":f"Average {rev_c} per row: {df[rev_c].mean():,.0f}.","chart_type":"bar","chart_config":{**base_cfg,"title":f"{rev_c} by {cat_c}"}}, time.time()-t0

    return {"answer":f"Your dataset has **{len(df):,} rows** and {len(df.columns)} columns. Ask about a specific metric!","insight":"Try: 'Which region had the highest revenue?' or 'Show trend over time'.","chart_type":None,"chart_config":None}, time.time()-t0

# ── Dispatcher ────────────────────────────────────────────────────────────────
def query(question: str, df: pd.DataFrame) -> tuple:
    if HAS_API:
        try:
            return call_claude(question, df)
        except Exception as e:
            st.warning(f"Claude API error ({e}) — using demo mode.")
    return demo_answer(question, df)

# ═════════════════════════════════════════════════════════════════════════════
# CHART RENDERER
# ═════════════════════════════════════════════════════════════════════════════
DARK = dict(paper_bgcolor="#1B2A3B",plot_bgcolor="#1B2A3B",font=dict(color="#E8F4F2",family="Sora"),
            xaxis=dict(gridcolor="#243447",linecolor="#243447"),yaxis=dict(gridcolor="#243447",linecolor="#243447"),
            margin=dict(l=40,r=20,t=48,b=40))
PAL  = ["#00C9A7","#FF6B6B","#FFD166","#74B9FF","#A29BFE","#FD79A8","#55EFC4","#FDCB6E"]

def render_chart(ct: str, cfg: dict, df: pd.DataFrame):
    if not ct or ct=="none" or not cfg: return
    try:
        op    = cfg.get("operation","raw")
        gcol  = cfg.get("group_col")
        acol  = cfg.get("agg_col")
        title = cfg.get("title","")
        asc   = not cfg.get("sort_desc", True)

        if op in ("groupby_sum","groupby_mean","groupby_count") and gcol in df.columns and acol in df.columns:
            if op=="groupby_sum":    pdf = df.groupby(gcol)[acol].sum().reset_index()
            elif op=="groupby_mean": pdf = df.groupby(gcol)[acol].mean().reset_index()
            else:                     pdf = df.groupby(gcol)[acol].count().reset_index()
            pdf = pdf.sort_values(acol, ascending=asc)
            xc, yc = gcol, acol
        else:
            pdf = df; xc = cfg.get("x_col") or gcol; yc = cfg.get("y_col") or acol

        if   ct=="bar":       fig = px.bar(pdf,x=xc,y=yc,title=title,color_discrete_sequence=PAL); fig.update_traces(marker_line_width=0)
        elif ct=="line":      fig = px.line(pdf,x=xc,y=yc,title=title,color_discrete_sequence=PAL,markers=True)
        elif ct=="pie":       fig = px.pie(pdf,values=yc,names=xc,title=title,color_discrete_sequence=PAL,hole=0.38); fig.update_traces(textfont_color="#E8F4F2")
        elif ct=="scatter":   fig = px.scatter(pdf,x=xc,y=yc,title=title,color_discrete_sequence=PAL)
        elif ct=="histogram":
            col = xc or (df.select_dtypes(include="number").columns[0] if len(df.select_dtypes(include="number").columns) else None)
            if not col: return
            fig = px.histogram(df,x=col,title=title,color_discrete_sequence=PAL)
        else: return

        fig.update_layout(**DARK)
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.warning(f"Chart render error: {e}")

# ═════════════════════════════════════════════════════════════════════════════
# SAMPLE DATA
# ═════════════════════════════════════════════════════════════════════════════
def load_sample() -> pd.DataFrame:
    p = os.path.join(os.path.dirname(__file__), "..", "sample_sales_data.csv")
    if os.path.exists(p):
        return pd.read_csv(p)
    import random; random.seed(42)
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    qs = {m:f"Q{(i//3)+1}" for i,m in enumerate(months)}
    rows=[]
    for _ in range(300):
        m=random.choice(months); rev=round(random.uniform(4000,120000),2)
        rows.append({"Month":m,"Quarter":qs[m],"Region":random.choice(["North","South","East","West","Central"]),
                     "Product":random.choice(["SaaS Pro","SaaS Starter","Enterprise Suite","Analytics Add-on","API Pack"]),
                     "Rep":f"Rep {random.randint(1,12)}","Revenue":rev,"Units":random.randint(5,500),
                     "Deals":random.randint(1,30),"Cost":round(rev*random.uniform(.3,.6),2)})
    df=pd.DataFrame(rows); df["Profit"]=(df["Revenue"]-df["Cost"]).round(2); return df

# ═════════════════════════════════════════════════════════════════════════════
# MAIN UI
# ═════════════════════════════════════════════════════════════════════════════

# API banner
if not HAS_API:
    st.markdown('<div class="api-warn"><strong>⚠ No API key</strong> — Demo Mode active. Set <code>ANTHROPIC_API_KEY</code> env var or <code>.streamlit/secrets.toml</code> for real Claude AI.</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="api-ok"><strong>✓ Claude AI connected</strong> — Model: <code>{MODEL}</code></div>', unsafe_allow_html=True)

# Hero
if st.session_state.df is None:
    st.markdown("""<div class="hero"><h1>Talk to your data.<br><em>Get answers instantly.</em></h1>
    <p>Upload a CSV and ask any business question in plain English. No SQL. No analyst ticket. Just answers in seconds.</p></div>""", unsafe_allow_html=True)

# Upload row
c1, c2, c3 = st.columns([3,1.1,1.1], gap="small")
with c1:
    uploaded = st.file_uploader("Upload", type=["csv","xlsx","xls"], label_visibility="collapsed")
with c2:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("📦 Load Sample Data", use_container_width=True):
        st.session_state.df=load_sample(); st.session_state.file_name="sample_sales_data.csv"
        st.session_state.messages=[]; st.session_state.last_ms=None; st.rerun()
with c3:
    st.markdown("<br>", unsafe_allow_html=True)
    st.download_button("⬇ Sample CSV", load_sample().to_csv(index=False).encode(),
                       "sample_sales_data.csv","text/csv", use_container_width=True)

if uploaded:
    try:
        df = pd.read_excel(uploaded) if uploaded.name.endswith((".xlsx",".xls")) else pd.read_csv(uploaded)
        st.session_state.df=df; st.session_state.file_name=uploaded.name
        st.session_state.messages=[]; st.session_state.last_ms=None; st.rerun()
    except Exception as e:
        st.error(f"Could not parse file: {e}")

# ── WORKSPACE ─────────────────────────────────────────────────────────────────
if st.session_state.df is not None:
    df    = st.session_state.df
    fname = st.session_state.file_name
    num   = df.select_dtypes(include="number").columns.tolist()
    rev_c = next((c for c in num if any(k in c.lower() for k in ["revenue","sales","amount","total","value"])), num[0] if num else None)

    # Stat bar
    html = '<div class="stat-row">'
    html += f'<div class="stat-card"><div class="v">{len(df):,}</div><div class="l">Rows</div></div>'
    html += f'<div class="stat-card"><div class="v">{len(df.columns)}</div><div class="l">Columns</div></div>'
    if rev_c:
        html += f'<div class="stat-card"><div class="v">{df[rev_c].sum():,.0f}</div><div class="l">Total {rev_c}</div></div>'
        html += f'<div class="stat-card"><div class="v">{df[rev_c].mean():,.0f}</div><div class="l">Avg {rev_c}</div></div>'
    html += f'<div class="stat-card"><div class="v">{df.isnull().sum().sum()}</div><div class="l">Nulls</div></div></div>'
    st.markdown(html, unsafe_allow_html=True)

    # Magic Moment timer banner
    if st.session_state.last_ms is not None:
        ms       = st.session_state.last_ms
        saved    = max(0, 600 - ms)
        st.markdown(f"""<div class="mm-banner">
          <div class="mm-icon">🪄</div>
          <div class="mm-text">
            <strong>Magic Moment</strong>
            <span>Answer generated in <b style="color:#FFD166">{ms:.2f}s</b> — 
            that's <b style="color:#00C9A7">{saved/60:.1f} minutes faster</b> than a manual Excel filter.</span>
          </div>
          <div class="mm-timer">{ms:.2f}s</div>
        </div>""", unsafe_allow_html=True)

    left, right = st.columns([1.05, 1.95], gap="large")

    with left:
        st.markdown(f'<div class="sh"><h3>📋 Data Preview</h3><span class="badge">{fname}</span></div>', unsafe_allow_html=True)
        st.dataframe(df.head(8), use_container_width=True, height=220, hide_index=True)

        # Suggestions
        cat  = df.select_dtypes(include="object").columns.tolist()
        cat_c= next((c for c in cat if any(k in c.lower() for k in ["region","product","category","segment","type","area"])), cat[0] if cat else None)
        date_c=next((c for c in df.columns if any(k in c.lower() for k in ["month","quarter","date","year","period"])), None)
        sugg = []
        if cat_c and rev_c:
            sugg += [f"Which {cat_c} had the highest {rev_c}?", f"Show breakdown of {rev_c} by {cat_c}", f"Total {rev_c} across all {cat_c}s"]
        if date_c and rev_c:
            sugg.append(f"Trend of {rev_c} over {date_c}")
        sugg.append("What are the key insights?")
        st.markdown('<div class="sh" style="margin-top:18px"><h3>💡 Try asking</h3></div>', unsafe_allow_html=True)
        st.markdown('<div class="chips">' + "".join(f'<span class="chip">{s}</span>' for s in sugg[:5]) + '</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="sh"><h3>💬 Ask Anything</h3><span class="badge">AI-POWERED</span></div>', unsafe_allow_html=True)

        # Chat history
        if st.session_state.messages:
            chat = '<div class="chat-wrap">'
            for m in st.session_state.messages:
                if m["role"]=="user":
                    chat += f'<div class="bu">{m["content"]}</div>'
                else:
                    body = m["content"].replace("**","<b>",1).replace("**","</b>",1)
                    chat += f'<div class="ba">{body}<div class="meta">{m.get("ts","")}</div></div>'
            st.markdown(chat + '</div>', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

        qi, bi = st.columns([5,1], gap="small")
        with qi:
            question = st.text_input("q", placeholder='e.g. "Which region had the highest revenue in Q1?"',
                                     label_visibility="collapsed", key="q_input")
        with bi:
            ask = st.button("Ask →", use_container_width=True)

        if ask and question.strip():
            with st.spinner("Analysing…"):
                result, elapsed = query(question.strip(), df)

            st.session_state.last_ms = elapsed
            ts  = f"{datetime.now().strftime('%H:%M')}  ·  {elapsed:.2f}s  ·  {'Claude AI' if HAS_API else 'Demo'}"
            ans = result.get("answer","No answer returned.")
            ins = result.get("insight","")
            st.session_state.messages.append({"role":"user","content":question.strip()})
            st.session_state.messages.append({"role":"assistant","content":ans+(f"\n\n💡 {ins}" if ins else ""),"ts":ts})

            ct = result.get("chart_type")
            cc = result.get("chart_config")
            if ct and ct!="none":
                st.markdown("---")
                st.markdown('<div class="sh"><h3>📊 Auto-Generated Visualization</h3><span class="badge">LIVE</span></div>', unsafe_allow_html=True)
                render_chart(ct, cc, df)

            st.rerun()
        elif ask:
            st.warning("Please type a question first.")

    with st.expander("🔍 Full Dataset"):
        st.dataframe(df, use_container_width=True, height=280, hide_index=True)
        st.download_button("⬇ Download CSV", df.to_csv(index=False).encode(), fname, "text/csv")

    if st.button("↩ Upload Different File"):
        st.session_state.df=None; st.session_state.messages=[]; st.session_state.last_ms=None; st.rerun()

# ── LANDING (no data) ─────────────────────────────────────────────────────────
else:
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div style="text-align:center;font-size:11px;color:#8FA8B8;letter-spacing:2px;text-transform:uppercase;margin-bottom:20px;">How The Magic Moment Works</div>', unsafe_allow_html=True)
    for col,(icon,title,desc) in zip(st.columns(4,gap="medium"),[
        ("📁","Upload CSV","Any sales, HR, ops or finance file — CSV or Excel"),
        ("💬","Ask in English",'"Which region had the highest revenue in Q1?"'),
        ("🧠","LLM Analyses","Claude converts your question into a precise data query"),
        ("⚡","Answer in ~2s","Clear text + auto-chart — replaces a 10-min Excel filter"),
    ]):
        with col:
            st.markdown(f'<div class="hiw"><div class="icon">{icon}</div><div class="title">{title}</div><div class="desc">{desc}</div></div>', unsafe_allow_html=True)

    st.markdown("""<div style="text-align:center;margin-top:24px;padding:14px;background:#1B2A3B;border-radius:10px;border:1px solid #243447;">
      <span style="font-size:12px;color:#8FA8B8;">🔑 <b style="color:#E8F4F2">Deployment:</b>
      Set <code style="color:#00C9A7">ANTHROPIC_API_KEY</code> as env var locally, or add to
      <code style="color:#00C9A7">.streamlit/secrets.toml</code> for Streamlit Cloud.</span></div>""", unsafe_allow_html=True)
