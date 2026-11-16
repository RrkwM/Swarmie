"""Player-owned multi-robot farm-plot driver.

Run from the repository root:
    python3 tools/player/farm_plot/main.py --origin -24,71,0 --width 4 --length 4 --robot <uuid1> --robot <uuid2>
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parents[2] / "sdk"
if str(SDK_ROOT) not in sys.path:
    sys.path.insert(0, str(SDK_ROOT))

from swarmie import BlockPos, SwarmieClient  # noqa: E402

from .cycle import FarmWorker  # noqa: E402
from .plot import assign_lanes  # noqa: E402


def _parse_pos(raw: str) -> BlockPos:
    parts = [int(p.strip()) for p in raw.split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("expected x,y,z")
    return BlockPos(parts[0], parts[1], parts[2])


def main() -> int:
    parser = argparse.ArgumentParser(description="Drive N Swarmies through a farm cycle")
    parser.add_argument("--host", default=os.environ.get("SWARMIE_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("SWARMIE_PORT", "25580")))
    parser.add_argument("--origin", type=_parse_pos, required=True, help="x,y,z of soil corner")
    parser.add_argument("--width", type=int, default=4)
    parser.add_argument("--length", type=int, default=4)
    parser.add_argument("--robot", action="append", required=True, help="robot UUID (repeatable)")
    args = parser.parse_args()

    lanes = assign_lanes(args.origin, args.width, args.length, len(args.robot))
    with SwarmieClient(args.host, args.port) as client:
        workers = [
            FarmWorker(client.robot(uuid), lane)
            for uuid, lane in zip(args.robot, lanes)
        ]
        while not all(w.done for w in workers):
            client.pump(timeout=0.02)
            for worker in workers:
                worker.step()
            time.sleep(0.05)

    print("Farm cycle complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
