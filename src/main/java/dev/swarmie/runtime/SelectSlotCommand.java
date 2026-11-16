package dev.swarmie.runtime;

import dev.swarmie.inventory.SwarmieInventory;

/** Synchronous selection of the robot's active inventory slot (0..8). */
final class SelectSlotCommand extends SwarmieCommand {
    private final SwarmieInventory inventory;
    private final int slot;

    SelectSlotCommand(long id, long submittedTick, SwarmieInventory inventory, int slot) {
        super(id, Type.SELECT_SLOT, submittedTick);
        this.inventory = inventory;
        this.slot = slot;
    }

    @Override
    protected void onStart(FlightTarget target) {
        this.inventory.setSelectedSlot(this.slot);
    }

    @Override
    protected String onTick(FlightTarget target) {
        return "selected slot " + this.slot;
    }

    @Override
    protected void onCancel(FlightTarget target) {
        // Slot selection is synchronous; nothing to interrupt.
    }
}
