"""Split a rectangular plot into disjoint per-robot lanes."""
from __future__ import annotations

from typing import List

from swarmie import BlockPos


def assign_lanes(
    origin: BlockPos, width: int, length: int, robot_count: int
) -> List[List[BlockPos]]:
    if robot_count < 1:
        raise ValueError("robot_count must be >= 1")
    lanes: List[List[BlockPos]] = [[] for _ in range(robot_count)]
    for dx in range(width):
        lane_idx = dx % robot_count
        zs = range(length) if (dx // robot_count) % 2 == 0 else range(length - 1, -1, -1)
        for dz in zs:
            lanes[lane_idx].append(BlockPos(origin.x + dx, origin.y, origin.z + dz))
    return lanes
