English | [简体中文](Player-Guide-zh-CN)

# Player Guide

> Short Wiki mirror. The versioned full guide is
> [docs/player-guide.md](https://github.com/RrkwM/Swarmie/blob/main/docs/player-guide.md).

## Requirements

- Minecraft 26.3
- Fabric Loader 0.20.1
- Fabric API 0.165.0+26.3
- Java 25

## Install

1. Download `swarmie-0.1.2.jar` from
   [Releases](https://github.com/RrkwM/Swarmie/releases/tag/v0.1.2).
2. Put it in `mods/` together with Fabric API.
3. Launch the game.

## Get a robot

`0.1.2` includes a craftable Swarmie Spawn Egg (4 iron ingots, 4 redstone, 1
copper ingot) in the Spawn Eggs creative tab. It creates a **new** robot; it
does not capture or restore an existing one. As an OP, `/summon swarmie:swarmie ~ ~ ~`
and `/swarmie spawn` also create robots.

When using an entity selector, use the namespaced ID:

```text
@e[type=swarmie:swarmie]
```

## First commands

```mcfunction
/swarmie spawn
/swarmie list
/swarmie select 0
/swarmie status
/swarmie fly 0.1 0 0 20
/swarmie stop
/swarmie results
```

All `/swarmie` commands require OP/permission level 2.

## Important limits

- The spawn egg creates new robots only; there is no capture/recall item.
- No GUI container support.
- Mining drops are not auto-collected passively (on `main`, explicit contact
  pickup is available via `COLLECT_ITEMS`).
- `inventory give` does not switch the selected slot; `use` uses the selected
  slot.
- Commands are interrupted on unload and do not resume.
- 0.1.2 is pre-1.0.

Full command reference, troubleshooting and lifecycle details:
[Player Guide](https://github.com/RrkwM/Swarmie/blob/main/docs/player-guide.md).
