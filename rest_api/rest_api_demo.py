#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Stripe REST API demo

What this script does:
1. Create a test customer
2. Create a PaymentIntent
3. Retrieve the PaymentIntent
4. Update the customer metadata
5. Create another PaymentIntent for state transition testing
6. Confirm the second PaymentIntent with a test card
7. Print observation data as pandas DataFrames

Required environment variable:
- STRIPE_SECRET_KEY
"""

import os
from pprint import pprint

import pandas as pd
import stripe


def setup_stripe_api_key() -> None:
    """Set the Stripe API key from an environment variable."""
    api_key = os.environ.get("STRIPE_SECRET_KEY")
    if not api_key:
        raise EnvironmentError(
            "STRIPE_SECRET_KEY is not set. "
            "Please export your Stripe test secret key before running this script."
        )
    stripe.api_key = api_key


def create_customer() -> stripe.Customer:
    """Create a test customer."""
    customer = stripe.Customer.create(
        email="test@example.com",
        name="Takeshi Test",
    )
    return customer


def create_payment_intent(customer_id: str) -> stripe.PaymentIntent:
    """Create a PaymentIntent using automatic payment methods."""
    intent = stripe.PaymentIntent.create(
        amount=500,
        currency="jpy",
        customer=customer_id,
        automatic_payment_methods={
            "enabled": True,
        },
    )
    return intent


def retrieve_payment_intent(intent_id: str) -> stripe.PaymentIntent:
    """Retrieve an existing PaymentIntent."""
    return stripe.PaymentIntent.retrieve(intent_id)


def update_customer_metadata(customer_id: str) -> stripe.Customer:
    """Update customer metadata."""
    updated_customer = stripe.Customer.modify(
        customer_id,
        metadata={"source": "python_script"},
    )
    return updated_customer


def create_test_payment_method() -> stripe.PaymentMethod:
    """Create a test card PaymentMethod."""
    payment_method = stripe.PaymentMethod.create(
        type="card",
        card={"token": "tok_visa"},
    )
    return payment_method


def create_payment_intent_for_confirmation(customer_id: str) -> stripe.PaymentIntent:
    """
    Create a PaymentIntent for confirmation testing.

    allow_redirects='never' is used to keep the flow simple in a local test environment.
    """
    intent = stripe.PaymentIntent.create(
        amount=500,
        currency="jpy",
        customer=customer_id,
        automatic_payment_methods={
            "enabled": True,
            "allow_redirects": "never",
        },
    )
    return intent


def confirm_payment_intent(intent_id: str, payment_method_id: str) -> stripe.PaymentIntent:
    """Confirm a PaymentIntent with a test PaymentMethod."""
    confirmed_intent = stripe.PaymentIntent.confirm(
        intent_id,
        payment_method=payment_method_id,
    )
    return confirmed_intent


def observe_payment_intent(intent: stripe.PaymentIntent) -> dict:
    """
    Extract key fields from a PaymentIntent.

    Stripe objects are not plain dicts, so access is done carefully.
    """
    return {
        "id": intent["id"],
        "object": intent["object"],
        "status": intent["status"],
        "amount": intent["amount"],
        "currency": intent["currency"],
        "customer": intent["customer"] if "customer" in intent else None,
        "payment_method": intent["payment_method"] if "payment_method" in intent else None,
        "created": intent["created"],
        "livemode": intent["livemode"],
        "metadata_str": str(intent["metadata"]) if "metadata" in intent else "",
    }


def observe_customer(customer: stripe.Customer) -> dict:
    """Extract key fields from a Customer object."""
    return {
        "id": customer["id"],
        "object": customer["object"],
        "email": customer["email"] if "email" in customer else None,
        "name": customer["name"] if "name" in customer else None,
        "created": customer["created"],
        "livemode": customer["livemode"],
        "metadata_str": str(customer["metadata"]) if "metadata" in customer else "",
    }


def print_section(title: str) -> None:
    """Print a section header."""
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def main() -> None:
    """Run the Stripe REST API demo end-to-end."""
    setup_stripe_api_key()

    print_section("1. Create a customer")
    customer = create_customer()
    pprint(customer)

    print_section("2. Create a PaymentIntent")
    intent = create_payment_intent(customer["id"])
    pprint(intent)

    print_section("3. Retrieve the PaymentIntent")
    retrieved = retrieve_payment_intent(intent["id"])
    pprint(retrieved)

    print_section("4. Update customer metadata")
    updated_customer = update_customer_metadata(customer["id"])
    pprint(updated_customer)

    print_section("5. Observe PaymentIntent and Customer objects")
    payment_obs = observe_payment_intent(intent)
    retrieved_obs = observe_payment_intent(retrieved)
    updated_customer_obs = observe_customer(updated_customer)

    print("\n[payment_obs]")
    pprint(payment_obs)
    print(pd.DataFrame([payment_obs]).to_string(index=False))

    print("\n[retrieved_obs]")
    pprint(retrieved_obs)
    print(pd.DataFrame([retrieved_obs]).to_string(index=False))

    print("\n[updated_customer_obs]")
    pprint(updated_customer_obs)
    print(pd.DataFrame([updated_customer_obs]).to_string(index=False))

    print_section("6. Compare created and retrieved PaymentIntent")
    comparison_df = pd.concat(
        [
            pd.DataFrame([payment_obs]).assign(source="created"),
            pd.DataFrame([retrieved_obs]).assign(source="retrieved"),
        ],
        ignore_index=True,
    )
    print(comparison_df.to_string(index=False))

    print_section("7. Create a test PaymentMethod")
    payment_method = create_test_payment_method()
    pprint(payment_method)

    print_section("8. Create another PaymentIntent for confirmation")
    intent2 = create_payment_intent_for_confirmation(customer["id"])
    pprint(intent2)

    print_section("9. Observe created state of the second PaymentIntent")
    payment_obs2 = observe_payment_intent(intent2)
    pprint(payment_obs2)
    print(pd.DataFrame([payment_obs2]).to_string(index=False))

    print_section("10. Retrieve the second PaymentIntent")
    retrieved2 = retrieve_payment_intent(intent2["id"])
    retrieved_obs2 = observe_payment_intent(retrieved2)
    pprint(retrieved_obs2)
    print(pd.DataFrame([retrieved_obs2]).to_string(index=False))

    print_section("11. Confirm the second PaymentIntent")
    confirmed_intent2 = confirm_payment_intent(intent2["id"], payment_method["id"])
    pprint(confirmed_intent2)

    print_section("12. Observe confirmed state")
    confirmed_obs2 = observe_payment_intent(confirmed_intent2)
    pprint(confirmed_obs2)
    print(pd.DataFrame([confirmed_obs2]).to_string(index=False))

    print_section("13. Compare created / retrieved / confirmed states")
    transition_df2 = pd.concat(
        [
            pd.DataFrame([payment_obs2]).assign(stage="created"),
            pd.DataFrame([retrieved_obs2]).assign(stage="retrieved"),
            pd.DataFrame([confirmed_obs2]).assign(stage="confirmed"),
        ],
        ignore_index=True,
    )
    print(transition_df2.to_string(index=False))


if __name__ == "__main__":
    main()

