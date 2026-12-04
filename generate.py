"""Generate reproducible synthetic checkout events."""
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

START = datetime(2026, 11, 1, tzinfo=timezone.utc)
STAGES = ("product_view", "add_to_cart", "checkout", "purchase")
RATES = {"desktop": (0.48, 0.75, 0.80), "mobile": (0.46, 0.58, 0.78)}


def generate(path):
    rng = random.Random(42)
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(("session_id", "device", "event_time", "event_name"))
        for session_id in range(1, 12001):
            device = rng.choices(list(RATES), weights=[40, 60])[0]
            timestamp = START + timedelta(seconds=rng.randrange(28 * 86400))
            writer.writerow((session_id, device, timestamp.isoformat(), STAGES[0]))
            for stage, probability in zip(STAGES[1:], RATES[device]):
                if rng.random() >= probability:
                    break
                timestamp += timedelta(seconds=rng.randrange(10, 300))
                writer.writerow((session_id, device, timestamp.isoformat(), stage))


if __name__ == "__main__":
    generate(Path("events.csv"))
