package dev.swarmie.contract;

/** Commands admitted to the public contract in the current refactor phase. */
public enum CommandType {
    TIMED_FLIGHT,
    STOP,
    MINE_BLOCK,
    USE_ITEM_ON_BLOCK,
    SELECT_SLOT,
    COLLECT_ITEMS
}
