"""Per-robot state machine for one full farm cycle."""
from __future__ import annotations

from typing import List, Optional

from swarmie import (
    BlockPos,
    CollectItems,
    CommandHandle,
    MineBlock,
    Robot,
    SelectSlot,
    UseItemOnBlock,
    Vec3,
)

from .crops import find_slot, is_air, is_farmland, is_mature_wheat, is_tillable
from .hover import step_towards


class FarmWorker:
    def __init__(self, robot: Robot, cells: List[BlockPos], hover_y_offset: float = 1.6):
        self.robot = robot
        self.cells = cells
        self.hover_y_offset = hover_y_offset
        self.cell_index = 0
        self.phase = "MOVE_TO_CELL" if cells else "DONE"
        self.pending: Optional[CommandHandle] = None

    @property
    def done(self) -> bool:
        return self.phase == "DONE"

    def step(self) -> None:
        if self.done:
            return
        if self.pending is not None:
            if not self.pending.is_terminal:
                return
            self.pending = None

        cell = self.cells[self.cell_index]
        above = BlockPos(cell.x, cell.y + 1, cell.z)
        hover_target = Vec3(cell.x + 0.5, cell.y + self.hover_y_offset, cell.z + 0.5)

        if self.phase == "MOVE_TO_CELL":
            if step_towards(self.robot, hover_target):
                self.phase = "CHECK_TILL"
            return

        if self.phase == "CHECK_TILL":
            obs = self.robot.observe_block(cell)
            if is_tillable(obs):
                slot = find_slot(self.robot.inventory(), "minecraft:iron_hoe")
                if slot is None:
                    slot = find_slot(self.robot.inventory(), "minecraft:wooden_hoe")
                if slot is not None:
                    self.pending = self.robot.submit(SelectSlot(slot))
                    self.phase = "TILL"
                    return
            self.phase = "CHECK_PLANT"
            return

        if self.phase == "TILL":
            self.pending = self.robot.submit(
                UseItemOnBlock(cell.x, cell.y, cell.z, "UP", Vec3(cell.x + 0.5, cell.y + 1.0, cell.z + 0.5))
            )
            self.phase = "CHECK_PLANT"
            return

        if self.phase == "CHECK_PLANT":
            if is_farmland(self.robot.observe_block(cell)) and is_air(self.robot.observe_block(above)):
                slot = find_slot(self.robot.inventory(), "minecraft:wheat_seeds")
                if slot is not None:
                    self.pending = self.robot.submit(SelectSlot(slot))
                    self.phase = "PLANT"
                    return
            self.phase = "CHECK_BONEMEAL"
            return

        if self.phase == "PLANT":
            self.pending = self.robot.submit(
                UseItemOnBlock(cell.x, cell.y, cell.z, "UP", Vec3(cell.x + 0.5, cell.y + 1.0, cell.z + 0.5))
            )
            self.phase = "CHECK_BONEMEAL"
            return

        if self.phase == "CHECK_BONEMEAL":
            crop = self.robot.observe_block(above)
            if not is_mature_wheat(crop) and not is_air(crop):
                slot = find_slot(self.robot.inventory(), "minecraft:bone_meal")
                if slot is not None:
                    self.pending = self.robot.submit(SelectSlot(slot))
                    self.phase = "BONEMEAL"
                    return
            self.phase = "CHECK_HARVEST"
            return

        if self.phase == "BONEMEAL":
            self.pending = self.robot.submit(
                UseItemOnBlock(above.x, above.y, above.z, "UP", Vec3(above.x + 0.5, above.y + 0.5, above.z + 0.5))
            )
            self.phase = "CHECK_BONEMEAL"
            return

        if self.phase == "CHECK_HARVEST":
            if is_mature_wheat(self.robot.observe_block(above)):
                self.pending = self.robot.submit(MineBlock(above.x, above.y, above.z))
                self.phase = "HOVER_DROPS"
                return
            self._advance_cell()
            return

        if self.phase == "HOVER_DROPS":
            drop_target = Vec3(above.x + 0.5, above.y + 0.35, above.z + 0.5)
            if step_towards(self.robot, drop_target):
                self.pending = self.robot.submit(CollectItems())
                self.phase = "NEXT_CELL"
            return

        if self.phase == "NEXT_CELL":
            self._advance_cell()

    def _advance_cell(self) -> None:
        self.cell_index += 1
        if self.cell_index >= len(self.cells):
            self.robot.clear_velocity()
            self.phase = "DONE"
        else:
            self.phase = "MOVE_TO_CELL"
