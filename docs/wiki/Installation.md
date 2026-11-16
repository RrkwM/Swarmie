English | [简体中文](Installation-zh-CN)

# Installation

## Requirements

| Component | Version |
|---|---|
| Minecraft | 26.3 |
| Fabric Loader | 0.20.1 |
| Fabric API | 0.165.0+26.3 |
| Java | 25 |

## Client

1. Install Fabric Loader 0.20.1 for Minecraft 26.3.
2. Download the release JAR:
   https://github.com/RrkwM/Swarmie/releases/tag/v0.1.2
3. Put `swarmie-0.1.2.jar` in the game `mods/` folder.
4. Put the matching Fabric API JAR in `mods/`.
5. Start the game with Java 25.

Verify the download:

```bash
sha256sum swarmie-0.1.2.jar
```

Windows (PowerShell):

```powershell
Get-FileHash .\swarmie-0.1.2.jar -Algorithm SHA256
```

The release page publishes the expected SHA-256 (`0883966f087167af65e0a079deec261c10577027de818738a688b3e71af7ce9a` for `swarmie-0.1.2.jar`).

## First robot

`0.1.2` includes a craftable spawn egg (`swarmie:swarmie_spawn_egg`: 4 iron
ingots, 4 redstone and 1 copper ingot) in the Spawn Eggs creative tab. It
always creates a new robot with an empty inventory; it does not capture, store
or recall an existing one.

An OP can also summon or inspect robots:

```mcfunction
/summon swarmie:swarmie ~ ~ ~
/swarmie status @e[type=swarmie:swarmie,limit=1]
```

## Dedicated server

A dedicated-server smoke test has not been completed. Use the client preview
unless you are prepared to test server startup yourself. The mod declares
`environment: "*"`, but that is not a claim of dedicated-server verification.
