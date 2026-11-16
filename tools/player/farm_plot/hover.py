"""Player-side closed-loop velocity controller.

Swarmie's host only exposes velocity setpoints and live state; closed-loop
position control lives in player code, not in the host or SDK.
"""
from __future__ import annotations

import math

from swarmie import Robot, Vec3


def step_towards(
    robot: Robot,
    target: Vec3,
    *,
    tolerance: float = 0.25,
    kp: float = 0.6,
    kd: float = 0.35,
    max_speed: float = 0.25,
) -> bool:
    """Issue one velocity setpoint toward ``target``; return True when arrived."""
    state = robot.state()
    dx = target.x - state.position.x
    dy = target.y - state.position.y
    dz = target.z - state.position.z
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dist <= tolerance:
        robot.clear_velocity()
        return True

    vx = kp * dx - kd * state.velocity.x
    vy = kp * dy - kd * state.velocity.y
    vz = kp * dz - kd * state.velocity.z
    speed = math.sqrt(vx * vx + vy * vy + vz * vz)
    if speed > max_speed and speed > 0.0:
        scale = max_speed / speed
        vx *= scale
        vy *= scale
        vz *= scale
    robot.set_velocity(Vec3(vx, vy, vz))
    return False
