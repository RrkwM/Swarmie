package dev.swarmie.runtime;

import dev.swarmie.interaction.InteractionHandler;
import dev.swarmie.interaction.InteractionOutcome;

/** Synchronous contact-pickup of item entities touching the robot's body. */
final class CollectItemsCommand extends SwarmieCommand {
    private final InteractionHandler handler;
    private InteractionOutcome outcome;

    CollectItemsCommand(long id, long submittedTick, InteractionHandler handler) {
        super(id, Type.COLLECT_ITEMS, submittedTick);
        this.handler = handler;
    }

    @Override
    protected void onStart(FlightTarget target) {
        this.outcome = this.handler.collectItems();
        if (this.outcome == null || !this.outcome.success()) {
            throw new CommandFailureException(this.outcome == null ? "no interaction outcome" : this.outcome.message());
        }
    }

    @Override
    protected String onTick(FlightTarget target) {
        return this.outcome == null ? "collected=0" : this.outcome.message();
    }

    @Override
    protected void onCancel(FlightTarget target) {
        // Collection is synchronous; nothing to interrupt.
    }
}
