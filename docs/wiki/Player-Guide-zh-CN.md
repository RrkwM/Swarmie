[English](Player-Guide) | 简体中文

# 玩家指南

> Wiki 简短镜像。版本化完整文档：
> [docs/player-guide.zh-CN.md](https://github.com/RrkwM/Swarmie/blob/main/docs/player-guide.zh-CN.md)。

## 前置条件

- Minecraft 26.3
- Fabric Loader 0.20.1
- Fabric API 0.165.0+26.3
- Java 25

## 安装

1. 从 [Releases](https://github.com/RrkwM/Swarmie/releases/tag/v0.1.2) 下载
   `swarmie-0.1.2.jar`；
2. 与 Fabric API 一起放入 `mods/`；
3. 启动游戏。

## 获得机器人

`0.1.2` 包含可合成 Swarmie 刷怪蛋（4 铁锭、4 红石、1 铜锭），位于“刷怪蛋”标签页。它只会创建**新**机器人，不会捕获或恢复已有机器人。OP 也可使用 `/summon swarmie:swarmie ~ ~ ~` 或 `/swarmie spawn`。

使用实体选择器时必须带命名空间：

```text
@e[type=swarmie:swarmie]
```

## 基础命令

```mcfunction
/swarmie spawn
/swarmie list
/swarmie select 0
/swarmie status
/swarmie fly 0.1 0 0 20
/swarmie stop
/swarmie results
```

所有 `/swarmie` 命令需要 OP/权限等级 2。

## 重要限制

- 刷怪蛋只会创建新机器人；没有捕获/召回物品；
- 不支持 GUI 容器；
- 挖掘掉落不会被动自动收集（`main` 分支已提供显式接触拾取命令 `COLLECT_ITEMS`）；
- `inventory give` 不切换选中槽；`use` 使用选中槽；
- 卸载时命令中断，不会恢复；
- 0.1.2 为 pre-1.0。

完整命令参考、生命周期与排障：
[玩家指南](https://github.com/RrkwM/Swarmie/blob/main/docs/player-guide.zh-CN.md)。
