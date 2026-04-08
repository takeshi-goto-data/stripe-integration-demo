# Stripe Integration Demo

This project demonstrates a basic Stripe integration using:

* REST API (PaymentIntent creation)
* Webhook handling
* SQLite database integration

The goal is to simulate a real-world payment processing flow with asynchronous event handling.

---

## Architecture

```
Client (REST)
   ↓
Stripe API (PaymentIntent)
   ↓
Webhook (event notification)
   ↓
Flask Server
   ↓
SQLite (event persistence)
```

---

## Features

* Create payment using Stripe REST API
* Receive payment events via webhook
* Handle success and failure scenarios
* Store events and payment status in SQLite

---

## Setup

### 1. Install dependencies

```bash
pip install stripe flask
```

---

### 2. Set environment variable

```bash
export STRIPE_SECRET_KEY=your_stripe_secret_key
```

---

### 3. Run REST API demo

```bash
python rest_api/rest_api_demo.py
```

---

### 4. Start webhook server

```bash
python webhook/stripe_webhook_server.py
```

or (with DB integration)

```bash
python webhook/stripe_webhook_server_db.py
```

---

### 5. Start Stripe CLI

```bash
stripe listen --forward-to localhost:4242/webhook
```

---

### 6. Trigger events

```bash
stripe trigger payment_intent.succeeded
stripe trigger payment_intent.payment_failed
```

---

## Example Events

* payment_intent.succeeded
* payment_intent.payment_failed
* charge.succeeded
* charge.failed

---

## Security

* API keys are NOT included in this repository
* Use environment variables to manage secrets
* Do not expose Stripe secret keys in code or notebooks

---

## Notes

* This project is for learning and demonstration purposes
* SQLite is used for simplicity (not production-ready)

---

## Author

Takeshi Goto
