
from datetime import datetime, timezone
import json
import random
import time
from pathlib import Path

# File paths
BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "config.json"
OUTPUT_FILE = BASE_DIR.parent / "data" / "generated" / "readings.jsonl"

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)


def load_config():
    """Load container details from config.json."""
    with CONFIG_FILE.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


# Load configuration
CONFIG = load_config()
INTERVAL_SECONDS = CONFIG["interval_seconds"]
CONTAINERS = CONFIG["containers"]

# Scenario tracking
READING_COUNT = 0

DRIFT_CONTAINER = "CNT-002"
SPIKE_CONTAINER = "CNT-005"

DRIFT_INCREASE = 0.15
SPIKE_INCREASE = 7.0

SPIKE_BATCH = 10
RECOVERY_START_BATCH = 11
RECOVERY_END_BATCH = 15
RECOVERY_DECREASE = 0.8


def validate_config():
    """Validate the simulator configuration."""

    if len(CONTAINERS) != 10:
        raise ValueError("Config must contain exactly 10 containers.")

    expected_ids = [
        f"CNT-{number:03d}"
        for number in range(1, 11)
    ]

    actual_ids = [
        container["container_id"]
        for container in CONTAINERS
    ]

    if actual_ids != expected_ids:
        raise ValueError(
            "Container IDs must be CNT-001 to CNT-010 in order."
        )

    for container in CONTAINERS:
        if container["commodity"] != "avocado":
            raise ValueError("All containers must carry avocado.")

        container["temperature"] = float(container["temperature"])
        container["humidity"] = float(container["humidity"])

        if "lat" not in container or "lon" not in container:
            raise ValueError("Every container must have lat and lon.")

    if INTERVAL_SECONDS <= 0:
        raise ValueError(
            "interval_seconds must be greater than zero."
        )


validate_config()


def generate_reading(container, timestamp):
    """Generate one sensor reading."""

    global READING_COUNT

    container_id = container["container_id"]

    # Normal small temperature variation
    temperature_change = random.uniform(-0.1, 0.1)

    # Scenario 1: Gradual temperature drift in CNT-002
    if container_id == DRIFT_CONTAINER:
        temperature_change += DRIFT_INCREASE

    # Scenario 2: One-time temperature spike in CNT-005
    if (
        container_id == SPIKE_CONTAINER
        and READING_COUNT == SPIKE_BATCH
    ):
        temperature_change += SPIKE_INCREASE

    # Scenario 3: Gradual recovery after the spike
    elif (
        container_id == SPIKE_CONTAINER
        and RECOVERY_START_BATCH
        <= READING_COUNT
        <= RECOVERY_END_BATCH
    ):
        temperature_change -= RECOVERY_DECREASE

    # Update temperature
    container["temperature"] += temperature_change

    # Keep normal readings within 4–12°C.
    # The spike batch is allowed to exceed 12°C.
    if not (
        container_id == SPIKE_CONTAINER
        and READING_COUNT == SPIKE_BATCH
    ):
        container["temperature"] = max(
            4.0, min(12.0, container["temperature"])
        )

    # Random humidity variation
    container["humidity"] += random.uniform(-0.5, 0.5)

    container["humidity"] = max(
        70.0, min(95.0, container["humidity"])
    )

    # Create reading using the existing data schema
    reading = {
        "container_id": container_id,
        "commodity": container["commodity"],
        "timestamp": timestamp,
        "temperature": round(container["temperature"], 2),
        "humidity": round(container["humidity"], 2),
        "vibration": round(random.uniform(0.1, 0.3), 2),
        "lat": round(container["lat"], 6),
        "lon": round(container["lon"], 6)
    }

    # Simulate small location movement
    container["lat"] += 0.0001
    container["lon"] += 0.0001

    return reading


def generate_readings():
    """Generate readings for all 10 containers."""

    global READING_COUNT

    readings = []
    READING_COUNT += 1

    timestamp = (
        datetime.now(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )

    for container in CONTAINERS:
        reading = generate_reading(container, timestamp)
        readings.append(reading)

    return readings


def save_readings(readings):
    """Append readings to readings.jsonl."""

    with OUTPUT_FILE.open("a", encoding="utf-8") as file:
        for reading in readings:
            file.write(json.dumps(reading) + "\n")


def print_readings(readings):
    """Print all container readings."""

    for reading in readings:
        print(json.dumps(reading))

    print("-" * 60)


def main():
    """Run the simulator continuously."""

    print("AtmoSync simulator started!")
    print("Tracking 10 avocado containers.")
    print(f"Reading interval: {INTERVAL_SECONDS} second(s)")
    print("Temperature drift: CNT-002")
    print("Temperature spike: CNT-005 at batch 10")
    print("Temperature recovery: CNT-005, batches 11 to 15")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            readings = generate_readings()

            save_readings(readings)
            print_readings(readings)

            time.sleep(INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nAtmoSync simulator stopped.")


if __name__ == "__main__":
    main()
