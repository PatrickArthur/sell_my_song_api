import stripe

class StripeService:
    def __init__(self, secret_key: str):
        stripe.api_key = secret_key
        self._stripe = stripe

    def create_checkout_session(self, price_id: str, success_url: str, cancel_url: str):
        return self._stripe.checkout.Session.create(
            mode="payment",
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url,
            cancel_url=cancel_url,
            allow_promotion_codes=True,
            billing_address_collection="auto",
        )

    def retrieve_session(self, session_id: str):
        return self._stripe.checkout.Session.retrieve(session_id)
