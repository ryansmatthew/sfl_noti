import argparse
import os
import time
import threading

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify

from core import BASE_DIR, SFLClient, create_notification_body, group_by_ready_time_window
from state import load_runtime_state, save_state
from utils import now_ms


load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)

# Global vars để share status
bot_status = {
    "last_run_at": 0,
    "last_checked_items": 0,
    "errors": [],
    "uptime": 0
}

@app.route('/status')
def status():
    return jsonify({
        "status": "running",
        "last_run_at": bot_status["last_run_at"],
        "last_checked_items": bot_status["last_checked_items"],
        "uptime_seconds": int((now_ms() - bot_status["uptime"]) / 1000),
        "recent_errors": bot_status["errors"][-5:]  # Last 5 errors
    })

def run_web_server(port=5000):
    app.run(host='0.0.0.0', port=port, debug=False)


def build_ready_event_id(item):
    rounded_ready_at = item["readyTime"] // 60000
    pet_action = f":{item['action']}" if item.get("action") else ""
    return f"ready:{item['category']}:{item['name']}{pet_action}:{rounded_ready_at}"


def send_telegram_message(text):
    token = os.getenv("TELEGRAM_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        raise RuntimeError("Missing TELEGRAM_TOKEN or TELEGRAM_CHAT_ID in .env")
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=10,
    )
    response.raise_for_status()


def prune_sent_event_ids(sent_event_ids, current_ms, max_age_ms):
    for key, timestamp in list(sent_event_ids.items()):
        if current_ms - int(timestamp) > max_age_ms:
            sent_event_ids.pop(key, None)


def build_ready_groups(items):
    groups = group_by_ready_time_window(items, 1)
    result = []
    for group in groups:
        result.append(
            {
                "body": create_notification_body(group),
                "ids": sorted(build_ready_event_id(item) for item in group["items"]),
            }
        )
    return result


def check_and_notify(client):
    global bot_status
    started_at = now_ms()
    state = load_runtime_state()
    sent_event_ids = state["sent_event_ids"]
    last_run_at = int(state.get("last_run_at", 0))
    snapshots = state["snapshots"]

    all_items = client.load_items()
    processed_items = client.process_items(all_items, mode="widget", current_time=started_at)

    newly_ready_items = [
        item
        for item in processed_items
        if isinstance(item.get("remainingSeconds"), (int, float))
        and item["remainingSeconds"] <= 0
        and last_run_at < item["readyTime"] <= started_at
    ]

    for group in build_ready_groups(newly_ready_items):
        event_id = f"group:{'|'.join(group['ids'])}"
        if event_id in sent_event_ids:
            continue
        send_telegram_message(f"🌻 Wake up, Bumpkin!\n{group['body']}")
        sent_event_ids[event_id] = started_at

    current_sick = client.get_current_sick_animals_snapshot(all_items)
    previous_sick = snapshots.get("sick_animals", {})
    newly_sick = [animal for key, animal in current_sick.items() if key not in previous_sick]
    if newly_sick:
        event_id = f"sick:{'|'.join(sorted(animal['id'] for animal in newly_sick))}"
        if event_id not in sent_event_ids:
            send_telegram_message(f"🤢 Animal Sick!\n{len(newly_sick)} " + ", ".join(animal["type"] for animal in newly_sick))
            sent_event_ids[event_id] = started_at
    snapshots["sick_animals"] = current_sick

    current_trades = client.get_current_completed_trades_snapshot(all_items)
    previous_trades = snapshots.get("completed_trades", {})
    newly_completed = [trade for key, trade in current_trades.items() if key not in previous_trades]
    if newly_completed:
        event_id = "trades:" + "|".join(sorted(f"{trade['type']}:{trade['id']}" for trade in newly_completed))
        if event_id not in sent_event_ids:
            body = f"{len(newly_completed)} {'deal is' if len(newly_completed) == 1 else 'deals are'} completed"
            send_telegram_message(f"💰 Deal Completed!\n{body}")
            sent_event_ids[event_id] = started_at
    snapshots["completed_trades"] = current_trades

    current_social = client.get_current_social_projects_snapshot(all_items)
    previous_social = snapshots.get("social_projects", {})
    newly_limited = [project for key, project in current_social.items() if key not in previous_social]
    if newly_limited:
        event_id = "social:" + "|".join(sorted(project["name"] for project in newly_limited))
        if event_id not in sent_event_ids:
            send_telegram_message(f"👷 Social Project Completed!\n{len(newly_limited)} " + ", ".join(project["name"] for project in newly_limited))
            sent_event_ids[event_id] = started_at
    snapshots["social_projects"] = current_social

    for power_name, power_data in client.get_current_power_snapshot(all_items).items():
        fire_at = int(power_data["nextAvailableAt"] - 8 * 60 * 60 * 1000)
        if last_run_at < fire_at <= started_at:
            event_id = f"power:{power_name}:{fire_at // 60000}"
            if event_id not in sent_event_ids:
                send_telegram_message(f"⚡ Soon!\n{power_name} in <8h")
                sent_event_ids[event_id] = started_at

    for pet_id, pet_data in client.get_current_pet_neglect_snapshot(all_items).items():
        fire_at = int(pet_data["fireDate"])
        if last_run_at < fire_at <= started_at:
            event_id = f"pet-neglect:{pet_id}:{fire_at // 60000}"
            if event_id not in sent_event_ids:
                send_telegram_message(f"💀 Pet Neglect!\n{pet_data['name']} neglected in <8h")
                sent_event_ids[event_id] = started_at

    state["last_run_at"] = started_at
    prune_sent_event_ids(sent_event_ids, started_at, 14 * 24 * 60 * 60 * 1000)
    save_state(state)
    bot_status["last_run_at"] = started_at
    bot_status["last_checked_items"] = len(processed_items)
    print(f"[run] checked {len(processed_items)} items at {started_at}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()

    interval_ms = int(os.getenv("SFL_CHECK_INTERVAL_MS", "60000"))
    client = SFLClient()

    # Start web server in background thread
    bot_status["uptime"] = now_ms()
    web_thread = threading.Thread(target=run_web_server, daemon=True)
    web_thread.start()
    print("[web] UI started on http://localhost:5000/status")

    check_and_notify(client)
    if args.once:
        return

    print(f"[bot] Monitoring started. Interval: {interval_ms}ms")
    while True:
        time.sleep(interval_ms / 1000)
        try:
            check_and_notify(client)
        except Exception as error:
            bot_status["errors"].append(str(error))
            print(f"[bot] Check failed: {error}")


if __name__ == "__main__":
    main()
