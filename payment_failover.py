"""Risk-aware payment notification with vendor failover."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from typing import Any

from openai import OpenAI


@dataclass(frozen=True)
class PaymentEvent:
    payment_id: str
    user_id: str
    amount_cents: int
    currency: str
    country: str
    risk_score: float


@dataclass(frozen=True)
class PaymentDecision:
    payment_id: str
    action: str
    message: str
    audit: dict[str, Any]


def decide_action(event: PaymentEvent) -> str:
    """Keep the business boundary deterministic and easy to review."""
    if event.amount_cents >= 100_000 or event.risk_score >= 0.8:
        return "review"
    return "approve"


def _client(base_url: str) -> OpenAI:
    key = os.environ["INFRAI_API_KEY"]
    return OpenAI(base_url=base_url, api_key=key)


def create_notification(event: PaymentEvent, *, primary_url: str = "https://api.infrai.cc/v1", backup_url: str = "https://api.infrai.cc/v1") -> PaymentDecision:
    action = decide_action(event)
    prompt = (
        "Write one terse, audit-friendly payment notification. "
        f"Payment {event.payment_id}: {action} for {event.amount_cents} {event.currency}."
    )
    messages = [{"role": "user", "content": prompt}]
    last_error: Exception | None = None
    for url in (primary_url, backup_url):
        try:
            response = _client(url).chat.completions.create(
                model="auto",
                messages=messages,
                temperature=0,
            )
            text = response.choices[0].message.content or "Payment decision recorded."
            return PaymentDecision(
                payment_id=event.payment_id,
                action=action,
                message=text,
                audit={"event": asdict(event), "provider_base_url": url},
            )
        except Exception as exc:  # a second provider endpoint gets the same request
            last_error = exc
    raise RuntimeError("notification providers unavailable") from last_error


def event_from_json(raw: str) -> PaymentEvent:
    data = json.loads(raw)
    return PaymentEvent(**data)
