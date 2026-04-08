#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Stripe Webhook Server (Local Development)

This server receives webhook events forwarded by Stripe CLI.

Usage:
1. Run this server:
   python stripe_webhook_server.py

2. In another terminal:
   stripe listen --forward-to localhost:4242/webhook

3. Trigger test events:
   stripe trigger payment_intent.succeeded
"""

from flask import Flask, request, jsonify

app = Flask(__name__)


def handle_event(event: dict) -> None:
    """Handle incoming Stripe webhook events."""
    event_type = event.get("type")
    data_object = event.get("data", {}).get("object", {})

    print("\n" + "=" * 60)
    print(f"event type: {event_type}")

    # Extract common fields if available
    object_id = data_object.get("id")
    status = data_object.get("status")

    if object_id:
        print(f"id: {object_id}")
    if status:
        print(f"status: {status}")

    # Event handling
    if event_type == "payment_intent.succeeded":
        print("=> Payment succeeded")

    elif event_type == "payment_intent.payment_failed":
        print("=> Payment failed")

    elif event_type == "payment_intent.created":
        print("=> PaymentIntent created")

    elif event_type == "charge.succeeded":
        print("=> Charge succeeded")

    elif event_type == "charge.failed":
        print("=> Charge failed")

    elif event_type == "charge.updated":
        print("=> Charge updated")

    else:
        print("=> Unhandled event")


@app.post("/webhook")
def webhook():
    """Webhook endpoint to receive Stripe events."""
    event = request.get_json()

    if not event:
        return jsonify({"error": "Invalid payload"}), 400

    handle_event(event)

    return jsonify({"received": True}), 200


def main():
    """Start the Flask development server."""
    app.run(port=4242)


if __name__ == "__main__":
    main()


