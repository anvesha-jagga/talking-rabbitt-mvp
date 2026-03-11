# 🐇 Talking Rabbitt — Conversational Analytics MVP

> **Talk to your enterprise data. Get instant answers. No SQL, no analysts, no waiting.**

---

## 🎯 What This Is

This is the **functional MVP** for **Talking Rabbitt** — a conversational intelligence layer that sits on top of enterprise data. It demonstrates the core "Magic Moment":

> A non-technical manager uploads a CSV, asks *"Which region had the highest revenue in Q1?"*, and gets a **clear text answer + auto-generated visualization in under 5 seconds**.

This replaces a 10-minute manual Excel filter with a 5-second conversation.

---

## Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/your-org/talking-rabbitt.git
cd talking-rabbitt
pip install -r requirements.txt
```

### 2. Set Your API Key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

> **No API key?** The app runs in smart Demo Mode using heuristic query parsing — great for demos without any cost.

### 3. Run the App

```bash
streamlit run src/app.py
```

Then open [http://localhost:8501](http://localhost:8501)

---

## ✨ Features

| Feature | Description |
|---|---|
| 📁 **CSV / Excel Upload** | Drag and drop any sales, HR, ops, or finance data file |
| 💬 **Natural Language Query** | Ask any business question in plain English |
| 🧠 **LLM-Powered Analysis** | Claude AI parses your question and queries the data |
| 📊 **Auto Visualization** | Bar, line, pie, scatter charts generated automatically |
| 💡 **Smart Insights** | Get a direct answer + one bonus insight beyond the question |
| 🎯 **Demo Mode** | Heuristic fallback works without any API key |
| 📦 **Sample Dataset** | Built-in sales dataset to test instantly |

---

## 🗂 Project Structure

```
talking-rabbitt/
├── src/
│   └── app.py              # Main Streamlit application
├── docs/
│   └── proposal.pdf        # Executive Proposal (Darwinbox)
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
└── README.md
```

---

## 🧠 How It Works

```
User uploads CSV
      │
      ▼
App extracts schema + sample rows
      │
      ▼
User asks a natural language question
      │
      ▼
Claude API receives: question + schema + stats + sample data
      │
      ▼
Claude returns JSON: { answer, insight, chart_type, chart_config }
      │
      ├─── Text answer displayed in chat bubble
      └─── Chart rendered via Plotly based on config
```

The LLM is instructed to return structured JSON, so the frontend can reliably render both the answer and the correct visualization type.

---

## 📊 Example Queries

Once you load the sample data (or your own CSV), try:

- *"Which region had the highest revenue?"*
- *"Show me a breakdown of sales by product"*
- *"What is the total revenue across all months?"*
- *"How does performance trend over time?"*
- *"Which product has the most deals?"*

---

## 🔧 Configuration

### Environment Variables

```bash
# Required for full AI mode
ANTHROPIC_API_KEY=sk-ant-...

# Optional: override default model
ANTHROPIC_MODEL=claude-sonnet-4-20250514
```

### Supported File Formats

- `.csv` — Comma-separated values
- `.xlsx` — Excel 2007+
- `.xls` — Excel legacy

---

## 🗺 Roadmap

Based on RICE-scored feature prioritization:

| Priority | Feature | RICE Score |
|---|---|---|
| 🔥 Must-Have | **Proactive Anomaly Alerts** — auto-detect KPI drops/spikes, push to Slack | 600 |
| ⚡ High | **Multi-Source Connector Hub** — Salesforce, HubSpot, Shopify, BigQuery | 320 |
| ⚡ High | **NL Report Builder** — "Create a weekly PDF summary" | 280 |

---

## 🏆 Competitive Positioning

| | Power BI | Tableau | ThoughtSpot | **Talking Rabbitt** |
|---|---|---|---|---|
| NL Query | Add-on | Add-on | Core | **Core (Day 1)** |
| Setup Time | Weeks | Months | Weeks+ | **< 1 Day** |
| Mid-Market Price | $10–20/u | $75–150/u | Custom | **Competitive** |
| Private Cloud | Azure only | Salesforce only | Limited | **✓ Full** |

---

## 📁 Deliverables (PM Challenge)

This repo covers all required deliverables:

- ✅ **Strategy Pitch Deck** — `docs/Talking_Rabbitt_Strategy_Deck.pptx`
- ✅ **Functional MVP** — `src/app.py` (this repo)
- ✅ **Custom Proposal** — `docs/Darwinbox_Executive_Proposal.pdf`
- ✅ **Public Repository** — this repo

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
  <strong>Talking Rabbitt</strong> · Own Your AI · <a href="https://rabbitt.ai">rabbitt.ai</a>
</div>
