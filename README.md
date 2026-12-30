# ⚡ Tradovate HFT Algorithmic Trading Bot (TradingView → Tradovate)

<p>
  <a href="https://github.com/dmcpofficial"><img src="https://img.shields.io/badge/Created_by-Pasindu_Dissanayaka_(@dmcpofficial)-18181B?style=flat-square&logo=github&logoColor=white" alt="Author" /></a>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-Async_Webhooks-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/HTTPX-Connection_Pooling-6366F1?style=flat-square" alt="HTTPX" />
  <img src="https://img.shields.io/badge/Flask-OSO_Brackets-18181B?style=flat-square&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/Pine_Script_v5-TradingView-131722?style=flat-square&logo=tradingview&logoColor=white" alt="Pine Script" />
  <img src="https://img.shields.io/badge/Tradovate-CME_Futures_API-F59E0B?style=flat-square" alt="Tradovate API" />
</p>

An ultra-low-latency **TradingView Webhook → Tradovate CME Futures (ES)** execution engine built for high-frequency scalping strategies. Includes both the **V8.5 Async FastAPI + HTTPX Connection-Pooled Server** (with automated 20-minute session heartbeat) and the **V7.2 Flask Background OSO Bracket Server** (native broker-side 15-tick stop-loss & trailing-exit cleanup), paired with **Pine Script** scalping strategies.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    TV["TradingView Alert\n(Pine Script Scalper)"] -->|POST /webhook JSON| API["FastAPI / Flask\nWebhook Engine"]
    API -->|HTTPX Pooled Async| Auth["Tradovate Auth +\n20-Min Heartbeat"]
    API -->|Entry Signal| OSO["Native OSO Bracket\nMarket + 15-Tick SL"]
    API -->|Trailing Exit Signal| Exit["Cancel Resting SL +\nClose Position"]
    OSO --> CME["Tradovate / CME ES Futures"]
    Exit --> CME
```

---

## ✨ Key Features
- **Ultra-Low Latency Async Engine (`server_v8.py`)**: FastAPI + persistent `httpx.AsyncClient` connection pooling avoids TCP/TLS handshake overhead on every signal.
- **Automated Session Heartbeat**: Background task pings Tradovate every 20 minutes and re-authenticates automatically to prevent session timeouts on 24/7 VPS deployments.
- **Native Broker-Side Safety Stop-Loss (`server_v7_flask.py`)**: Places `placeoso` bracket orders with a native resting Stop-Loss (`15 ticks / 3.75 pts` on ES) and automatically cancels resting stops on TradingView trailing-TP exit signals.
- **Non-Blocking Webhook Response**: Returns `200 OK` immediately so TradingView webhooks never time out during order execution.
- **Pine Script Strategies (`pine_script/`)**: Base and optimized scalper scripts ready for TradingView webhook alerts.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Async Execution (V8.5)** | Python 3.11+, FastAPI, Uvicorn, HTTPX (`AsyncClient` pooling), `asyncio` |
| **Bracket Engine (V7.2)** | Flask, Requests, Background Threading, Tradovate OSO API |
| **Trading Strategy** | TradingView Pine Script v5, JSON Webhook Alerts |
| **Exchange / Broker** | Tradovate REST API (Demo & Live CME Futures) |

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your Tradovate Demo/Live credentials (never commit `.env`):
```bash
cp .env.example .env
```

### 3. Run the Bot
```bash
# V8.5 FastAPI + HTTPX Pooling + Heartbeat
python server_v8.py

# Or V7.2 Flask + Native OSO Bracket Orders
python server_v7_flask.py
```

### 4. TradingView Alert Webhook Payload Example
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
This repository is provided for educational and algorithmic-trading engineering demonstration purposes only. Always test thoroughly on a **Tradovate Demo** account before live trading.

---

## 👨‍💻 Author
**Pasindu Dissanayaka** ([`@dmcpofficial`](https://github.com/dmcpofficial)) — Backend & Algorithmic Trading Developer.
