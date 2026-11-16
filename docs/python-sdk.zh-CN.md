[English](python-sdk.md) | 简体中文

# Python SDK

> 状态：`0.1.3`（`main` `0.1.3-SNAPSHOT`），仅使用 Python 3.9+ 标准库，pre-1.0。
> 它使用现有的 localhost JSONL 开发传输，不是远程或带认证的接口。

## 1. 这是什么

SDK 是 Adapter JSONL 协议之上的一层轻量、类型化的 Python 封装：

- `SwarmieClient`：负责一条连接、机器人发现、事件（`pump()`、`poll_events()`）和会话状态；
- `Robot`：绑定**一个明确 UUID**，不会隐式切换目标；
- `CommandHandle`：跟踪一条已提交命令，从确认到终态，包含取消与超时；
- `RobotInfo`、`RobotState`、`SetpointAck`、`CommandResult`、`EventBatch` 和类型化异常使失败显式可见。

支持的命令：

```text
TIMED_FLIGHT
STOP
MINE_BLOCK
USE_ITEM_ON_BLOCK
SELECT_SLOT
COLLECT_ITEMS
```

SDK 还暴露实时自身状态 `Robot.state()`、稳定的 9 槽库存快照 `Robot.inventory()`、
显式单方块观察 `Robot.observe_block()` 以及持久速度 setpoint（`Robot.set_velocity()` /
`clear_velocity()`）。当前不包含寻路、`MoveTo`、命名、GUI 容器、区域/实体/传感器观察或朝向 setpoint。

## 2. 启用传输

传输**默认关闭**。在 Minecraft 运行目录创建 `config/swarmie-transport.json`：

```json
{
  "enabled": true,
  "port": 25580,
  "maxConnections": 4,
  "maxLineBytes": 8192,
  "maxOutboundEvents": 256
}
```

重启世界/客户端，日志应出现：

```text
Local JSONL transport listening on 127.0.0.1:25580
```

监听地址固定为 loopback，没有认证、TLS 或多用户安全模型；不要暴露到网络。
传输与协议细节见 [`local-transport.zh-CN.md`](local-transport.zh-CN.md)。

## 3. 导入

包位于 `tools/sdk/swarmie`，目前没有 `pip` 包。运行自定义脚本时，把 `tools/sdk` 加入 `PYTHONPATH`：

```bash
PYTHONPATH=/path/to/Swarmie/tools/sdk python3 my_script.py
```

或在脚本中显式插入路径（位于 `tools/sdk/examples/` 内的示例脚本中，`parents[1]` 即为 `tools/sdk`）：

```python
import sys
from pathlib import Path
sys.path.insert(0, "/path/to/Swarmie/tools/sdk")  # 示例目录内可用 Path(__file__).resolve().parents[1]
from swarmie import SwarmieClient, TimedFlight, Vec3, Stop
```

在 VS Code 中补全可配置：

```json
{ "python.analysis.extraPaths": ["./tools/sdk"] }
```

`tools/sdk/examples` 下的可运行示例会自行处理路径。

## 4. 发现并选择机器人

```python
from swarmie import SwarmieClient, RobotNotFound

with SwarmieClient("127.0.0.1", 25580) as client:
    print(client.epoch, client.protocol)
    for info in client.robots():
        print(info.robot_id, info.lifecycle.value, info.dimension, info.position)

    robot = client.robot("3f2a...")  # 精确 UUID；不存在时抛 RobotNotFound
    print(robot.status().lifecycle.value)
```

`robot(uuid)` 查询注册表快照并精确匹配 UUID。SDK 不会默认选择第一台已加载
机器人。`UNLOADED` / `REMOVED` 会作为生命周期状态返回；对这类机器人提交会被
服务端明确拒绝（`ROBOT_NOT_LOADED` / `ROBOT_REMOVED`）。

`SwarmieClient.from_env()` 读取 `SWARMIE_HOST` 与 `SWARMIE_PORT`。
所有方法都是同步的；每个线程使用一个独立 client。

## 5. 实时自身状态与持久速度

### 5.1 读取状态

`Robot.state()` 发起服务端 `state` 请求，返回权威实时位置、实际速度、yaw/pitch、
维度、生命周期及作为新鲜度标记的 `server_tick`（区别于 `RobotInfo` 中的注册表元数据）：

```python
state = robot.state()
print(state.server_tick, state.position, state.velocity, state.yaw, state.pitch)
if not state.lifecycle.is_loaded:
    ...
```

### 5.2 库存与显式方块观察

```python
from swarmie import BlockPos, ObservationStatus

inventory = robot.inventory()
print(inventory.server_tick, inventory.selected_slot)
for slot in inventory.slots:          # 固定按 0..8 顺序
    if not slot.empty:
        print(slot.slot, slot.item_id, slot.count)

block = robot.observe_block(BlockPos(10, 64, -3))
print(block.server_tick, block.status)
if block.status is ObservationStatus.OK:
    print(block.block.block_id, block.block.properties, block.block.air)
else:
    print(block.reason)              # UNLOADED 不是空气
```

### 5.3 持久速度 setpoint

```python
ack = robot.set_velocity(Vec3(0.1, 0.0, 0.0))
print(ack.accepted, ack.active, ack.revision, ack.effective_velocity)

ack = robot.clear_velocity()
print(ack.accepted, ack.active)
```

- setpoint 是持久速度目标，**不是** `TimedFlight` 动作，不进入动作 FIFO；
- 服务端将超过 `0.35` 格/tick 的速度钳位并设置 `clamped=True`；
- 速度 setpoint 与 `TimedFlight`/`Stop` 互斥占用运动通道（冲突时返回 `MOTION_CHANNEL_BUSY`）。

## 6. 提交、等待、查询

```python
from swarmie import TimedFlight, Vec3

handle = robot.submit(TimedFlight(Vec3(0.1, 0.0, 0.0), 20))
print(handle.ack.status.value, handle.state.value)   # ACCEPTED QUEUED

result = handle.wait(timeout=15.0)                   # 只返回终态
print(result.state.value, result.error, result.message)
```

`SubmitAck.ACCEPTED` 只表示入站边界接受了请求。`handle.state` 会经历
`QUEUED`/`RUNNING`；只有 `wait()` 返回终态 `CommandResult`
（`SUCCEEDED`、`FAILED`、`CANCELLED`、`INTERRUPTED`）。

`CommandResult` 字段：

```text
robot_id, correlation_id, internal_command_id, state, error, message,
event_type, sequence, server_tick, from_ack, had_gap
```

`from_ack=True` 表示终态来自重复提交的 ack（因为没有可用的保留终态事件），
它是已知状态，不是新事件。

## 7. 取消

```python
ack = handle.cancel()                 # CancelAck
print(ack.status.value)               # ACCEPTED / ALREADY_TERMINAL / UNKNOWN
result = handle.wait(timeout=10.0)    # COMMAND_CANCELLED 事件
```

- `ACCEPTED` 只表示取消请求已排队；终态事件才是权威结果；
- `ALREADY_TERMINAL` 携带已知状态，`wait()` 会返回；
- `UNKNOWN` 表示 correlation 已不可知；`cancel_and_wait()` 抛
  `CancelUnknown`，不会伪装成功；
- 被拒绝的取消（例如 correlation 属于另一台机器人）抛 `CancelRejected`。

## 8. 失败必须显式

| 情况 | SDK 行为 |
|---|---|
| UUID 不存在 | `RobotNotFound` |
| 机器人未加载/已移除/不可用 | 状态/库存/观察抛 `RobotNotLoaded`；动作提交抛 `CommandRejected` |
| 提交被拒绝（未加载/已移除/队列满/冲突） | `CommandRejected`，携带结构化 ack |
| setpoint 被拒绝（通道占用/参数无效等） | `SetpointRejected`，携带结构化 ack |
| 目标区块未加载/越界 | `BlockObservation.status` 为 `UNLOADED`/`OUT_OF_BOUNDS` |
| 方块坐标格式非法 | 本地抛 `ValueError`；原始传输畸形报 `ServerError(INVALID_ARGUMENT)` |
| 命令超时未完成 | `WaitTimeout`，携带 handle 和当前状态 |
| 取消未知 | `CancelUnknown`（或返回 `status=UNKNOWN` 的 `CancelAck`） |
| 连接关闭/重置 | `ConnectionClosed` |
| 请求无响应 | `RequestTimeout` |
| 协议级 `error` 消息 | `ServerError`，含 `code`/`message` |
| 事件游标遗漏 | `client.missed=True`；`wait()` 在结果未终态时抛 `EventGapError`，已终态则 `result.had_gap=True` |
| 服务器 epoch 变化 | `SessionChangedError`；pending handle 无法完成 |

## 9. 事件、重连与会话

`wait()` 读取推送事件批次，并按 correlation id 路由；其他机器人的事件会被
保存，不会丢弃。`client.poll_events()` 用客户端游标发起读取请求；`client.pump()` 拉取并向等待中的 handle 分发事件，适合单线程多机器人非阻塞循环。

- `client.last_sequence` 只在事件真正应用后前进；
- `client.missed` 与 `client.gap` 暴露丢失区间；SDK 不会伪造缺失事件；
- `client.reconnect()` 打开新连接：
  - 同一 `serverEpoch`：从游标补读，返回 `SessionInfo(resumed=True)`；
  - epoch 不同：pending handle 失效、游标重置，返回
    `SessionInfo(resumed=False)`；旧 handle 的 `wait()` 抛
    `SessionChangedError`。

重连是重新同步，不保证断开期间发布的事件仍被保留。

## 10. 示例

| 脚本 | 用途 |
|---|---|
| [`01_list_robots.py`](../tools/sdk/examples/01_list_robots.py) | 只读的机器人列表与元数据 |
| [`02_fly_and_stop.py`](../tools/sdk/examples/02_fly_and_stop.py) | 明确 UUID、短飞行、检查结果、停止 |
| [`03_cancel_command.py`](../tools/sdk/examples/03_cancel_command.py) | 启动长飞行、取消、读取终态 |
| [`04_mine_block.py`](../tools/sdk/examples/04_mine_block.py) | 可选的会改变世界的挖掘示例 |
| [`05_curve_flight.py`](../tools/sdk/examples/05_curve_flight.py) | 持续读取实时状态并通过持久速度 setpoint 沿 3D 曲线飞行 |
| [`06_farm_workflow.py`](../tools/sdk/examples/06_farm_workflow.py) | 单次耕地播种并通过库存/方块观察确认副作用 |

在仓库根目录运行：

```bash
python3 tools/sdk/examples/01_list_robots.py
python3 tools/sdk/examples/02_fly_and_stop.py --robot <uuid> --duration 20
python3 tools/sdk/examples/05_curve_flight.py --robot <uuid> --duration 15
python3 tools/sdk/examples/06_farm_workflow.py --robot <uuid> --farmland=-23,72,1
```

Windows (PowerShell)：

```powershell
python tools/sdk/examples/01_list_robots.py
python tools/sdk/examples/02_fly_and_stop.py --robot <uuid> --duration 20
python tools/sdk/examples/05_curve_flight.py --robot <uuid> --duration 15
python tools/sdk/examples/06_farm_workflow.py --robot <uuid> --farmland=-23,72,1
```

位于 SDK 包之外的玩家侧多机器人耕作循环脚本见 [`tools/player/farm_plot/main.py`](../tools/player/farm_plot/main.py)。
端到端 smoke test 仍在 [`tools/client/swarmie_client.py`](../tools/client/swarmie_client.py)；它已改用 SDK，并接受 `--robot <uuid>`。

## 11. 测试

```bash
python3 -m unittest discover -s tools/sdk/tests -v
```

Windows (PowerShell)：

```powershell
python -m unittest discover -s tools/sdk/tests -v
```

测试使用可控的进程内 mock server，覆盖消息编解码、请求/响应关联、精确 UUID
选择、ack 与终态区别、超时、取消与终态、重复提交、拒绝、连接关闭、服务端
错误、同 epoch 重连、epoch 变化、事件遗漏、机器人隔离、实时状态解析、库存/方块观察解析、setpoint 接受/替换/清除与拒绝。它**不能替代**真实 Minecraft 集成测试；真实集成服务端实测见 [`api-v1-runtime-validation.md`](api-v1-runtime-validation.md)。

## 12. 限制

- 仅 localhost 开发传输；默认关闭、loopback、无认证/TLS；
- 支持 `TIMED_FLIGHT`、`STOP`、`MINE_BLOCK`、`USE_ITEM_ON_BLOCK`、`SELECT_SLOT` 与 `COLLECT_ITEMS`；其余公共操作为实时自身状态、库存、显式单方块观察与速度 setpoint；没有 MoveTo、容器、命名、LOS 或批量接口；
- 同步、单线程 API；没有 asyncio 或后台任务框架；
- 无跨进程持久化：命令/事件历史仅属于当前服务器会话；
- Python SDK `0.1.3`（`0.1.3-SNAPSHOT`）与 Adapter 契约 `0.1` 均为 pre-stable。
