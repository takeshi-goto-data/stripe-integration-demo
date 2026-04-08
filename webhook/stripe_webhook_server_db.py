#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Stripe Webhook Server with SQLite

- Receives webhook events
- Stores event history
- Updates PaymentIntent state
"""

import sqlite3
from datetime import datetime

from flask import Flask, request, jsonify

DB_PATH = "stripe.db"

app = Flask(__name__)


# -------------------------
# DB setup
# -------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Event log table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            event_id TEXT PRIMARY KEY,
            event_type TEXT,
            object_id TEXT,
            status TEXT,
            received_at TEXT
        )
    """)

    # PaymentIntent state table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS payment_intents (
            payment_intent_id TEXT PRIMARY KEY,
            status TEXT,
            amount INTEGER,
            currency TEXT,
            customer_id TEXT,
            updated_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# -------------------------
# DB insert/update
# -------------------------
def save_event(event_id, event_type, object_id, status):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        INSERT OR IGNORE INTO events (
            event_id, event_type, object_id, status, received_at
        ) VALUES (?, ?, ?, ?, ?)
    """, (
        event_id,
        event_type,
        object_id,
        status,
        datetime.utcnow().isoformat()
    ))

    conn.commit()
    conn.close()


def upsert_payment_intent(obj):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO payment_intents (
            payment_intent_id, status, amount, currency, customer_id, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(payment_intent_id)
        DO UPDATE SET
            status=excluded.status,
            amount=excluded.amount,
            currency=excluded.currency,
            customer_id=excluded.customer_id,
            updated_at=excluded.updated_at
    """, (
        obj.get("id"),
        obj.get("status"),
        obj.get("amount"),
        obj.get("currency"),
        obj.get("customer"),
        datetime.utcnow().isoformat()
    ))

    conn.commit()
    conn.close()


# -------------------------
# Event handler
# -------------------------
def handle_event(event: dict):
    event_type = event.get("type")
    event_id = event.get("id")

    data_object = event.get("data", {}).get("object", {})

    object_id = data_object.get("id")
    status = data_object.get("status")

    print("\n" + "=" * 60)
    print(f"event type: {event_type}")
    print(f"event id: {event_id}")
    print(f"object id: {object_id}")
    print(f"status: {status}")

    # Save event history
    save_event(event_id, event_type, object_id, status)

    # Handle PaymentIntent
    if event_type.startswith("payment_intent"):
        upsert_payment_intent(data_object)

    # Simple logging
    if event_type == "payment_intent.succeeded":
        print("=> Payment succeeded")

    elif event_type == "payment_intent.payment_failed":
        print("=> Payment failed")

    elif event_type == "payment_intent.created":
        print("=> PaymentIntent created")

    else:
        print("=> Other event")


# -------------------------
# Flask endpoint
# -------------------------
@app.post("/webhook")
def webhook():
    event = request.get_json()

    if not event:
        return jsonify({"error": "Invalid payload"}), 400

    handle_event(event)

    return jsonify({"received": True}), 200


# -------------------------
# Main
# -------------------------
def main():
    init_db()
    print("DB initialized:", DB_PATH)
    app.run(port=4242)


if __name__ == "__main__":
    main()


