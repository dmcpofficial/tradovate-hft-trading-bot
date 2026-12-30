<p align="center">
  <img src="assets/banner.svg" alt="Tradovate HFT Algorithmic Trading Bot" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/dmcpofficial"><img src="https://img.shields.io/badge/Created_by-Pasindu_Dissanayaka_(@dmcpofficial)-18181B?style=flat-square&logo=github&logoColor=white" alt="Author" /></a>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-Async_Webhooks-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/HTTPX-Connection_Pooling-6366F1?style=flat-square" alt="HTTPX" />
  <img src="https://img.shields.io/badge/Flask-OSO_Brackets-18181B?style=flat-square&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/Pine_Script_v5-TradingView-131722?style=flat-square&logo=tradingview&logoColor=white" alt="Pine Script" />
  <img src="https://img.shields.io/badge/Tradovate-CME_ES_Futures-F59E0B?style=flat-square" alt="Tradovate API" />
</p>

<h1 align="center">⚡ Tradovate HFT Algorithmic Trading Bot</h1>

<p align="center">
  <strong>Production-grade TradingView Webhook → Tradovate CME Futures (ES) execution engine</strong> built for high-frequency scalping — engineered for minimal slippage, zero webhook timeouts, and native broker-side risk protection.
</p>

---

## 🎯 Engineering Value & Performance Highlights

| Challenge in Retail Algo Trading | How This Bot Solves It | Real-World Value |
| :--- | :--- | :--- |
| **Slow cold HTTPS handshakes** (~250–600 ms per order) | Persistent `httpx.AsyncClient` connection pooling (`server_v8.py`) | **Sub-50 ms** warm order dispatch & dramatically reduced ES scalping slippage |
| **TradingView 3-second webhook timeout** | Non-blocking async / background worker returns `200 OK` instantly | **0 dropped signals** even during volatile CME market open spikes |
| **VPS disconnects leaving naked positions** | Native Tradovate `placeoso` bracket order attaches a **15-tick (3.75 pt) Stop-Loss** directly on the broker (`server_v7_flask.py`) | **Account stays protected** at the exchange level even if the server goes offline |
| **Silent Tradovate token expiry on 24/7 VPS** | Automated **20-minute async Heartbeat** pings session & auto-reauthenticates | **Hands-free 24/7 uptime** across Asian, London, and NY futures sessions |
| **Orphaned stop orders after trailing TP** | Exit signal handler cancels resting stops before closing the net position | **Prevents accidental reverse entries** from leftover stop orders |

---

## 📸 System Showcase

| Architecture & Execution Overview | High-Frequency Signal Flow |
| :---: | :---: |
| ![Bot Showcase 1](assets/bot_showcase_1.png) | ![Bot Showcase 2](assets/bot_showcase_2.png) |

---

## 🏗️ Execution Architecture

```mermaid
flowchart LR
    TV["TradingView Alert\n(Pine Script v5 Scalper)"] -->|POST /webhook JSON| API["FastAPI V8.5 / Flask V7.2\nNon-Blocking Webhook"]
    API -->|Persistent HTTPX Pool| Auth["Tradovate Auth +\n20-Min Heartbeat"]
    API -->|Entry Signal| OSO["Native OSO Bracket\nMarket + 15-Tick SL"]
    API -->|Trailing Exit Signal| Exit["Cancel Resting SL +\nClose Net Position"]
    OSO --> CME["Tradovate / CME ES Futures"]
    Exit --> CME
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Async Execution (V8.5)** | Python 3.11+, FastAPI, Uvicorn, HTTPX (`AsyncClient` pooling), `asyncio` |
| **Bracket Engine (V7.2)** | Flask, Requests, Background Threading, Tradovate OSO REST API |
| **Trading Strategy** | TradingView Pine Script v5 (`pine_script/scalper_base.pine`, `scalper_v2.pine`) |
| **Broker & Market** | Tradovate REST API (Demo & Live CME E-mini S&P 500 Futures) |

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and enter your Tradovate Demo/Live credentials (`.env` is gitignored):
```bash
cp .env.example .env
```

### 3. Run the Execution Server
```bash
# V8.5 — FastAPI + HTTPX Connection Pooling + 20-Min Heartbeat
python server_v8.py

# V7.2 — Flask + Native Broker-Side OSO 15-Tick Stop-Loss Brackets
python server_v7_flask.py
```

### 4. TradingView Alert Webhook JSON
```json
{
  "action": "{{strategy.order.action}}",
  "order_id": "{{strategy.order.id}}",
  "price": {{strategy.order.price}},
  "qty": {{strategy.order.contracts}}
}
```

---

## ⚠️ Disclaimer
Provided for algorithmic-trading engineering demonstration and educational purposes. Always validate strategies and order sizing on a **Tradovate Demo** account before live trading.

---

<div align="center">
Designed &amp; engineered by <a href="https://github.com/dmcpofficial"><strong>Pasindu Dissanayaka (@dmcpofficial)</strong></a> &bull; High-Speed Python Trading &amp; Automation Systems.
</div>
