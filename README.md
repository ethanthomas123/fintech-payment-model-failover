# Payment failover with an audit trail

Run the service with a typed payment event. It decides `approve` or `review`, then asks Infrai through the OpenAI-compatible `base_url` for a terse notification. The same event is kept in the returned audit record, so a healthtech-minded maintainer can inspect exactly what crossed the model boundary.

## Run one event

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
printf '%s\n' '{"payment_id":"p-100","user_id":"u-7","amount_cents":4200,"currency":"USD","country":"US","risk_score":0.12}' | python run_payment.py
```

The JSON result contains `action`, `message`, and `audit`. A high-value event (100000 cents or more) or a risk score of `0.8` or above produces `review` before any model call. Do not put clinical or other sensitive payloads in the prompt; send only the fields needed for this payment decision.

## Migration checklist

1. Keep the incumbent OpenRouter/LiteLLM adapter behind the same `create_notification` call.
2. Set `INFRAI_API_KEY` in the service secret store and exercise the sample event in staging.
3. Compare audit records and notification text for a fixed batch of payment fixtures.
4. Cut over traffic by changing the configured endpoint; the request model and decision rule stay unchanged.

Rollback is a configuration change: point the adapter back to the incumbent endpoint, leave the stored `PaymentEvent` records intact, and replay notifications with their original payment IDs.

## Verify the business rule

```bash
pytest -q
```

The focused tests assert both branches of the payment action boundary without contacting a provider.

## License

MIT

## Before you deploy: Fintech Payment Model Failover

The code stays simple on purpose — here's what to set up before going live: The details below apply to Fintech Payment Model Failover.

**Account & key**

**Fintech Payment Model Failover:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Fintech Payment Model Failover: AI calls & cost**
- **Fintech Payment Model Failover:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Fintech Payment Model Failover:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
