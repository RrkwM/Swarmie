"""Player-side world and inventory interpretation.

The host returns raw block IDs, properties and slot items; the player program
decides what "tillable", "mature wheat" or "hoe" means.
"""
from __future__ import annotations

from typing import Optional

from swarmie import BlockObservation, InventoryState, ObservationStatus


def is_tillable(obs: BlockObservation) -> bool:
    if obs.status is not ObservationStatus.OK or obs.block is None:
        return False
    return obs.block.block_id in {"minecraft:dirt", "minecraft:grass_block"}


def is_farmland(obs: BlockObservation) -> bool:
    if obs.status is not ObservationStatus.OK or obs.block is None:
        return False
    return obs.block.block_id == "minecraft:farmland"


def is_air(obs: BlockObservation) -> bool:
    if obs.status is not ObservationStatus.OK or obs.block is None:
        return False
    return obs.block.air


def is_mature_wheat(obs: BlockObservation) -> bool:
    if obs.status is not ObservationStatus.OK or obs.block is None:
        return False
    return (
        obs.block.block_id == "minecraft:wheat"
        and str(obs.block.properties.get("age", "")) == "7"
    )


def find_slot(inventory: InventoryState, item_id: str) -> Optional[int]:
    for slot in inventory.slots:
        if not slot.empty and slot.item_id == item_id:
            return slot.slot
    return None
