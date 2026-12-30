import os
import threading
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

# Tradovate API Details (loaded from environment variables — never hardcode secrets)
API_URL = os.getenv("TRADOVATE_API_URL", "https://demo.tradovateapi.com/v1")
SYMBOL = os.getenv("TRADOVATE_SYMBOL", "ESZ6")
STOP_LOSS_POINTS = float(os.getenv("STOP_LOSS_POINTS", "3.75"))  # 15 ticks on ES

CREDENTIALS = {
    "name": os.getenv("TRADOVATE_USERNAME", ""),
    "password": os.getenv("TRADOVATE_PASSWORD", ""),
    "appId": os.getenv("TRADOVATE_APP_ID", "scalper1"),
    "appVersion": "7.2",
    "cid": int(os.getenv("TRADOVATE_CID", "0") or "0"),
    "sec": os.getenv("TRADOVATE_SECRET", ""),
    "deviceId": os.getenv("TRADOVATE_DEVICE_ID", ""),
}


def get_access_token() -> str | None:
    try:
        response = requests.post(f"{API_URL}/auth/accesstokenrequest", json=CREDENTIALS, timeout=10)
        return response.json().get("accessToken")
    except Exception:
        return None


def get_account_id(token: str):
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    response = requests.get(f"{API_URL}/account/list", headers=headers, timeout=10)
    if response.status_code == 200 and len(response.json()) > 0:
        return response.json()[0].get("id")
    return None


def cancel_all_orders(token: str) -> None:
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    response = requests.get(f"{API_URL}/order/list", headers=headers, timeout=10)
    if response.status_code == 200:
        for order in response.json():
            if order.get("ordStatus") in ("Working", "PendingNew", "Accepted"):
                requests.post(
                    f"{API_URL}/order/cancelorder",
                    headers=headers,
                    json={"orderId": order["id"]},
                    timeout=10,
                )
                print(f"[CANCELLED] Removed resting Stop Loss: {order['id']}")


def close_positions(token: str, account_id: int) -> bool:
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    response = requests.get(f"{API_URL}/position/list", headers=headers, timeout=10)
    if response.status_code == 200:
        for pos in response.json():
            net_pos = pos.get("netPos", 0)
            if net_pos != 0:
                action = "Sell" if net_pos > 0 else "Buy"
                qty = abs(int(net_pos))
                payload = {
                    "accountSpec": CREDENTIALS["name"],
                    "accountId": account_id,
                    "action": action,
                    "symbol": SYMBOL,
                    "orderQty": qty,
                    "orderType": "Market",
                    "isAutomated": True,
                }
                print(f"[EXECUTING] Closing Open Position: {action} {qty}...")
                requests.post(f"{API_URL}/order/placeorder", headers=headers, json=payload, timeout=10)
                return True
    return False


def place_bracket_order(token: str, account_id: int, action: str, qty: int, price: float) -> dict:
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    if action.lower() == "buy":
        exit_action = "Sell"
        stop_price = round(price - STOP_LOSS_POINTS, 2)
    else:
        exit_action = "Buy"
        stop_price = round(price + STOP_LOSS_POINTS, 2)

    payload = {
        "accountSpec": CREDENTIALS["name"],
        "accountId": account_id,
        "action": action,
        "symbol": SYMBOL,
        "orderQty": qty,
        "orderType": "Market",
        "isAutomated": True,
        "bracket1": {
            "action": exit_action,
            "orderType": "Stop",
            "stopPrice": stop_price,
            "isAutomated": True,
        },
    }

    print(f"[EXECUTING] Sending {action} {qty} @ {price} with native SL ({stop_price})...")
    response = requests.post(f"{API_URL}/order/placeoso", headers=headers, json=payload, timeout=10)
    try:
        return response.json()
    except Exception:
        print(f"[TRADOVATE ERROR] -> {response.text}")
        return {"error": response.text}


def process_trading_signal(data: dict) -> None:
    tv_action = str(data.get("action", "")).lower()
    order_id = str(data.get("order_id", ""))
    price = data.get("price")

    try:
        qty = max(1, int(float(data.get("qty", 1))))
    except Exception:
        qty = 1

    token = get_access_token()
    account_id = get_account_id(token) if token else None
    if not token or not account_id:
        print("[ERROR] Tradovate authentication or account lookup failed.")
        return

    if "Exit" in order_id:
        print(f"[EXIT SIGNAL] Trailing Stop Hit ({order_id}) — cancelling SL & closing position...")
        cancel_all_orders(token)
        close_positions(token, account_id)
        return

    if tv_action not in ("buy", "sell") or price is None:
        return

    order_response = place_bracket_order(token, account_id, tv_action.capitalize(), qty, float(price))
    if "error" not in order_response:
        print(f"[TRADOVATE RESPONSE] -> {order_response}")


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json or {}
    print(f"\n[SIGNAL RECEIVED] -> {data}")
    threading.Thread(target=process_trading_signal, args=(data,), daemon=True).start()
    return jsonify({"status": "success", "message": "Signal accepted for background execution"}), 200


if __name__ == "__main__":
    print("==================================================")
    print("PYTHON BOT V7.2 IS RUNNING (BACKGROUND OSO BRACKETS)")
    print("Waiting for TradingView webhooks on: http://127.0.0.1:5000/webhook")
    print("==================================================")
    app.run(port=5000)
