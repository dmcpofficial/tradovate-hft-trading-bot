import asyncio
import os
import httpx
from fastapi import FastAPI, Request
import uvicorn

app = FastAPI(title="Tradovate HFT Trading Bot (V8.5)")

# Tradovate API configuration (loaded from environment variables — never hardcode secrets)
TRADOVATE_API_URL = os.getenv("TRADOVATE_API_URL", "https://demo.tradovateapi.com/v1")
USERNAME = os.getenv("TRADOVATE_USERNAME", "")
PASSWORD = os.getenv("TRADOVATE_PASSWORD", "")
APP_ID = os.getenv("TRADOVATE_APP_ID", "scalper1")
CLIENT_ID = os.getenv("TRADOVATE_CID", "")
CLIENT_SECRET = os.getenv("TRADOVATE_SECRET", "")
ACCOUNT_SPEC = os.getenv("TRADOVATE_ACCOUNT_SPEC", USERNAME)
ACCOUNT_ID = int(os.getenv("TRADOVATE_ACCOUNT_ID", "0") or "0")
SYMBOL = os.getenv("TRADOVATE_SYMBOL", "ESZ6")

# Global HTTPX client with connection pooling for ultra-low latency execution
client = httpx.AsyncClient(timeout=10.0)
access_token: str | None = None


async def authenticate() -> None:
    global access_token
    if not USERNAME or not PASSWORD:
        print("[WARN] TRADOVATE_USERNAME / TRADOVATE_PASSWORD not set in environment.")
        return
    auth_url = f"{TRADOVATE_API_URL}/auth/accesstokenrequest"
    payload = {
        "name": USERNAME,
        "password": PASSWORD,
        "appId": APP_ID,
        "appVersion": "8.5",
        "cid": CLIENT_ID,
        "sec": CLIENT_SECRET,
    }
    response = await client.post(auth_url, json=payload)
    if response.status_code == 200:
        data = response.json()
        access_token = data.get("accessToken")
        print("[AUTH] Successfully authenticated with Tradovate!")
    else:
        print(f"[AUTH FAILED] {response.text}")


async def heartbeat_loop() -> None:
    """Background loop to keep the Tradovate session hot every 20 minutes."""
    while True:
        await asyncio.sleep(1200)
        if access_token:
            try:
                ping_url = f"{TRADOVATE_API_URL}/account/list"
                headers = {"Authorization": f"Bearer {access_token}"}
                start_time = asyncio.get_event_loop().time()
                response = await client.get(ping_url, headers=headers)
                latency = (asyncio.get_event_loop().time() - start_time) * 1000
                if response.status_code == 200:
                    print(f"[HEARTBEAT] Connection ACTIVE! Latency: {latency:.1f} ms")
                else:
                    print("[HEARTBEAT WARNING] Re-authenticating...")
                    await authenticate()
            except Exception as exc:
                print(f"[HEARTBEAT ERROR] {exc}")


@app.on_event("startup")
async def startup_event() -> None:
    print("==================================================")
    print("PYTHON BOT V8.5 (FASTAPI + POOLING + HEARTBEAT) IS RUNNING!")
    print("Waiting for TradingView webhooks on: /webhook")
    print("==================================================")
    await authenticate()
    asyncio.create_task(heartbeat_loop())


@app.post("/webhook")
async def receive_webhook(request: Request):
    try:
        data = await request.json()
        print(f"\n[SIGNAL RECEIVED] -> {data}")

        action = str(data.get("action", "")).lower()
        price = data.get("price")
        qty = max(1, int(float(data.get("qty", 1))))

        if access_token and action in ("buy", "sell"):
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            }
            order_payload = {
                "accountSpec": ACCOUNT_SPEC,
                "accountId": ACCOUNT_ID,
                "action": "Buy" if action == "buy" else "Sell",
                "symbol": SYMBOL,
                "orderType": "Market",
                "orderQty": qty,
                "isAutomated": True,
            }
            print(f"[EXECUTING] Processing {action.upper()} x{qty} @ {price}...")
            # Uncomment below to enable live/demo order dispatch:
            # res = await client.post(f"{TRADOVATE_API_URL}/order/placeorder", json=order_payload, headers=headers)
            _ = (headers, order_payload)

        return {"status": "success", "message": "Signal processed with ultra-low latency"}
    except Exception as exc:
        print(f"[WEBHOOK ERROR] {exc}")
        return {"status": "error", "message": str(exc)}


if __name__ == "__main__":
    host = os.getenv("BOT_HOST", "0.0.0.0")
    port = int(os.getenv("BOT_PORT", "8000"))
    uvicorn.run("server_v8:app", host=host, port=port, reload=False)
