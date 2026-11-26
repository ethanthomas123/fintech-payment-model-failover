#!/usr/bin/env python3
import json
import sys

from payment_failover import create_notification, event_from_json


def main() -> None:
    raw = sys.stdin.read() or '{"payment_id":"p-100","user_id":"u-7","amount_cents":4200,"currency":"USD","country":"US","risk_score":0.12}'
    result = create_notification(event_from_json(raw))
    print(json.dumps(result.__dict__, sort_keys=True))


if __name__ == "__main__":
    main()
