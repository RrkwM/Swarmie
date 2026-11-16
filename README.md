# Swarmie

English | [简体中文](README.zh-CN.md)

[![CI](https://github.com/RrkwM/Swarmie/actions/workflows/ci.yml/badge.svg)](https://github.com/RrkwM/Swarmie/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/RrkwM/Swarmie)](https://github.com/RrkwM/Swarmie/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> Programmable hovering robots for Minecraft 26.3 / Fabric, with a
> Minecraft-independent Adapter contract.

Repository: https://github.com/RrkwM/Swarmie  
Latest release: https://github.com/RrkwM/Swarmie/releases/tag/v0.1.2
Wiki: https://github.com/RrkwM/Swarmie/wiki

## What it is

Swarmie adds a real Minecraft `Entity` with:

- server-authoritative three-axis hovering, native collision and persistence;
- a 9-slot robot inventory;
- native block/item interaction through a temporary FakePlayer;
- per-robot Runtime FIFO: timed flight, stop, mining, item-on-block (plus
  `SELECT_SLOT` and `COLLECT_ITEMS` on `main`);
- independent world query and local sensing;
- a pure Java `:contract` module with public Adapter submission, cancellation,
  results, lifecycle events, idempotency and batches;
- a bounded registry/event store and a default-off localhost JSONL development
  transport;
- a standard-library Python SDK for discovery, explicit-UUID selection,
  self-state, inventory, explicit block observation, submit/wait/cancel,
  `pump()` and epoch/gap-aware recovery.

It is **not** an AI, pathfinding, task-orchestration, GUI-container or
remote-network project.

## Current status

| Item | Status |
|---|---|
| Version | `0.1.3-SNAPSHOT` on `main`; latest release `0.1.2` (pre-1.0) |
| Java | 25 required |
| Minecraft | 26.3 |
| Fabric Loader / API | 0.20.1 / 0.165.0+26.3 |
| CI | passing |
| JUnit | 75 passing |
| Release JAR | `swarmie-0.1.2.jar` |
| JAR SHA-256 | `0883966f087167af65e0a079deec261c10577027de818738a688b3e71af7ce9a` |
| Development JAR | `swarmie-0.1.3-SNAPSHOT.jar` |

The Adapter contract is `0.1` and still pre-stable.

## Install (players)

Requirements: Minecraft 26.3, Fabric Loader 0.20.1, Fabric API 0.165.0+26.3,
Java 25.

1. Download `swarmie-0.1.2.jar` from
   [Releases](https://github.com/RrkwM/Swarmie/releases/tag/v0.1.2).
2. Put it in `mods/` together with Fabric API.
3. Start the game with Java 25.

**0.1.2 is an admin/developer pre-1.0 release.** It includes the craftable
robot spawn egg; an OP can also create a robot with:

```mcfunction
/summon swarmie:swarmie ~ ~ ~
```

The `0.1.2` release includes the craftable
`swarmie:swarmie_spawn_egg` (four iron ingots, four redstone, one copper ingot,
added in `0.1.1`) in the Spawn Eggs creative tab. Using the egg creates a new
robot with a fresh UUID and empty inventory; it does not capture, store or
restore an existing robot. `/summon` remains supported.

Then:

```mcfunction
/swarmie status @e[type=swarmie:swarmie,limit=1]
/swarmie fly @e[type=swarmie:swarmie] 0.1 0 0 20
/swarmie stop @e[type=swarmie:swarmie]
```

Full player instructions, commands and troubleshooting:
**[Player Guide](docs/player-guide.md)**.

## Build (developers)

Requires JDK 25 and Git. The first build downloads Gradle, Minecraft and Fabric
dependencies from the official repositories.

```bash
git clone https://github.com/RrkwM/Swarmie.git
cd Swarmie
./gradlew test
./gradlew build
./gradlew runClient
```

Windows:

```powershell
.\gradlew.bat test
.\gradlew.bat build
.\gradlew.bat runClient
```

Output:

```text
build/libs/swarmie-0.1.3-SNAPSHOT.jar
```

Python SDK tests (standard library only; no Minecraft required):

```bash
python3 -m unittest discover -s tools/sdk/tests -v
```

Windows (PowerShell):

```powershell
python -m unittest discover -s tools/sdk/tests -v
```

Architecture, Adapter API, test strategy and extension boundaries:
**[Developer Guide](docs/developer-guide.md)**.

## Architecture

```text
Minecraft layer
  Entity / native movement, collision, blocks/items
        │
Runtime + capabilities
  FIFO, InteractionActor, WorldQuery, LocalSensor
        │
Adapter layer
  pure-Java contract, registry, events, inbound/outbound queues, transport
        │
Future external control plane
```

Hard rules:

- `contract/` must not depend on Minecraft/Fabric/Loom;
- Runtime owns scheduling, not world access;
- native block/item behavior stays native;
- external clients use Adapter contracts, not `SwarmieEntity`;
- debug commands are not public API.

## Documentation

| Audience / topic | Document |
|---|---|
| Player install, commands, lifecycle, troubleshooting | [`docs/player-guide.md`](docs/player-guide.md) |
| Developer setup, architecture, Adapter, testing | [`docs/developer-guide.md`](docs/developer-guide.md) |
| Language policy / 中文文档 | [`docs/LANGUAGE.md`](docs/LANGUAGE.md) |
| Contract fields, errors and serialization | [`docs/adapter-contract.md`](docs/adapter-contract.md) |
| Current Python/JSONL API quick reference | [`docs/api-current.md`](docs/api-current.md) |
| Registry, lifecycle, serverEpoch, event ring | [`docs/adapter-registry.md`](docs/adapter-registry.md) |
| Inbound/outbound, idempotency, batch, cancel | [`docs/adapter-io.md`](docs/adapter-io.md) |
| Adapter commands: state, side effects, limits | [`docs/adapter-command-specs.md`](docs/adapter-command-specs.md) |
| Local JSONL/Python development transport | [`docs/local-transport.md`](docs/local-transport.md) |
| Python SDK (discovery, commands, events) | [`docs/python-sdk.md`](docs/python-sdk.md) |
| Minimal farming preparation workflow | [`docs/farming-workflow.md`](docs/farming-workflow.md) |
| DCPU-16/MMIO entity bridge spike | [`docs/dcpu-mmio-bridge-experiment.md`](docs/dcpu-mmio-bridge-experiment.md) |
| SDB v0 device bus ABI (draft) | [`docs/device-bus-v0.md`](docs/device-bus-v0.md) |
| 0.1.2 release notes | [`docs/releases/v0.1.2.md`](docs/releases/v0.1.2.md) |
| Semantic versioning and release process | [`docs/versioning.md`](docs/versioning.md) |
| Changelog | [`CHANGELOG.md`](CHANGELOG.md) |
| Test evidence matrix | [`docs/test-matrix.md`](docs/test-matrix.md) |
| Contribution rules | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Maintainer handoff (`0.1.0` historical snapshot) | [`HANDOFF.md`](HANDOFF.md) |
| Wiki source/mirror | [`docs/wiki/Home.md`](docs/wiki/Home.md) / [GitHub Wiki](https://github.com/RrkwM/Swarmie/wiki) |

## Versioning and releases

Swarmie follows [Semantic Versioning 2.0.0](https://semver.org/). `main` is on
`0.1.3-SNAPSHOT`; `0.1.2` is the current feature release and `0.1.0` was the
first public pre-1.0 release. See [`docs/versioning.md`](docs/versioning.md) for
bump rules and the release checklist.

Release assets include the JAR and its `.sha256`.

## Known limitations

- The spawn egg only creates a new robot; there is no item that
  picks up, stores or recalls an existing robot.
- GUI containers (chest/furnace/hopper/...) are not supported by the FakePlayer
  path; an API success is not confirmed container side effects.
- Mining drops stay in the world; they are not passively auto-collected (on
  `main`, explicit contact pickup is available via `COLLECT_ITEMS`).
- Commands are interrupted on unload and do not resume after reload.
- Dedicated-server, second-client, LOS and several collision/scale boundaries
  remain unverified.
- The localhost JSONL transport is default-off, loopback-only and has no
  authentication/TLS/remote security model; the Python SDK is a development
  interface on top of it, not a remote API.
- The Adapter contract is 0.x and may change.

## License

MIT — see [`LICENSE`](LICENSE).
