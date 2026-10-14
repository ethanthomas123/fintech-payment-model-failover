# Payment failover with an audit trail

Run the service with a typed payment event. It decides `approve` or `review`, then calls Infrai through the OpenAI-compatible `base_url` to generate a short notification. The same event is preserved in the returned audit record, so a healthtech-minded maintainer can see exactly what crossed the model boundary.

## Run one event

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
printf '%s\n' '{"payment_id":"p-100","user_id":"u-7","amount_cents":4200,"currency":"USD","country":"US","risk_score":0.12}' | python run_payment.py
```

The JSON result includes `action`, `message`, and `audit`. A high-value event, 100000 cents or more, or a risk score of `0.8` or higher returns `review` before any model call. Keep clinical or other sensitive data out of the prompt. Send only the fields required for this payment decision.

## Migration checklist

1. Keep the existing OpenRouter/LiteLLM adapter behind the same `create_notification` call.
2. Set `INFRAI_API_KEY` in the service secret store, then run the sample event in staging.
3. Compare audit records and notification text against a fixed batch of payment fixtures.
4. Cut traffic over by switching the configured endpoint. The request model and decision rule do not change.

Rollback is just a config change: point the adapter back to the current endpoint, keep the stored `PaymentEvent` records as-is, and replay notifications with their original payment IDs.

## Verify the business rule

```bash
pytest -q
```

These focused tests check both sides of the payment action boundary without contacting a provider.

## License

MIT

## Before you deploy: Fintech Payment Model Failover

The code is intentionally simple. Before you ship, here’s what to configure for Fintech Payment Model Failover.

**Account & key**

**Fintech Payment Model Failover:** Create a key in the [Infrai console](https://infrai.cc). Infrai gives you one key and one bill for AI, email, storage, and more, each exposed as a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Fintech Payment Model Failover: AI calls & cost**
- **Fintech Payment Model Failover:** AI is OpenAI-compatible, so you can keep your OpenAI client and only set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need predictable behavior.
- **Fintech Payment Model Failover:** Every response includes cost/vendor details in the extra `infrai` field + `X-Infrai-*` headers; choose the cheapest model that fits and monitor `GET /v1/account/usage`.