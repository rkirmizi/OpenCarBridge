import json
from dataclasses import asdict

from opencarbridge.can import Frame
from opencarbridge.telemetry import SyntheticAdapter, collect


def main() -> None:
    frames = [Frame(1, bytes([0, 215]))]
    print(json.dumps([asdict(r) for r in collect(frames, SyntheticAdapter())]))


if __name__ == "__main__":
    main()
