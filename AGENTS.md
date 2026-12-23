# CSCS 开发与运行约定

适用于本目录及所有子目录。开始工作先看用户当前要求、[README](README.md) 和本次改动涉及的阶段记录或 `docs/` 文档。历史命令只作参考，执行前遵守下列机器分工。

## 代码机只做轻量工作

- 允许少量读取目录和文本、编辑代码与文档、通过共享队列提交任务、低频查询状态和查看已有结果。修改共享脚本或资源前，先确认运行中和排队中的任务是否依赖它们。
- **禁止在代码机运行项目、构建或测试。** 即使只跑一个用例、检查语法、启动 Godot 无界面模式、导入一个模型或试跑几秒，也交给目标机。不要启动原包程序、Windows 批处理、Godot、Blender 或 worker。
- 环境探测、安装依赖、编译、静态检查、批量搜索与统计、素材扫描与转换、生成目录表和导航数据、渲染、截图、转码、性能测试、文件校验、打包、导出和批量复制都走目标机队列。不要因代码机缺少工具调整已在目标机验证的版本或配置。
- 目标机未确认、队列离线或资源不足时，继续可做的文本工作，记录待运行项和阻塞原因。禁止退回代码机执行、擅自切机或重启服务。共享盘可见不代表可以登录目标机，不假定有 SSH。

## 共享路径与临时文件

所有任务统一在 [tmp/任务tasks](tmp/任务tasks/) 下按编号建立独立子目录，存放任务说明、运行脚本、任务 ID、日志和结果。正式工程改动仍放在对应源码或资源目录。首次 [CPU 队列测试](tmp/任务tasks/001_2026-12-19_22-30_CPU计算测试/README.md) 已通过，每次提交仍须重新核实目标机。

| 用途 | 路径 |
| --- | --- |
| CSCS 项目根目录 | `/mnt/gyfs_llm/cchaocchen/Inpaint-Anything/CSOLdzb_chs3/cscs` |
| 双队列工具 | `/mnt/gyfs_llm/cchaocchen/gpu_cpu_worker` |
| 两端各自的临时目录根 | `/data/home/cchaocchen/codex-tmp` |

- **两端都禁止向 `/tmp` 写文件。** 每个任务使用独立临时子目录，在各自机器上为主进程和子进程设置 `TMPDIR`、`TMP`、`TEMP`。同时检查工具缓存、编译中间文件、渲染帧、Godot 用户目录、Blender 临时目录、X11 套接字和锁。无法保证重定向时，先解决路径问题再运行。
- 两端同名临时目录不保证互通。正式代码、脚本、交付物和验收记录保存在共享项目中。`cscs/tmp/` 含历史验收记录，禁止当作系统临时目录批量清理。不要清理其他任务的缓存，也不要把 worker 运行根用作工作目录。

## 每次提交前核实目标机

先读双队列工具目录下的 `README.md` 和 `AGENTS.md`。CSCS 使用用户指定并核实的运行根。参考项目曾使用 `/mnt/gyfs_llm/cchaocchen/worker_runs/lyra_h20_01`，该记录不能证明当前授权或在线状态。不要沿用其他项目的账号、解释器、卡号或启动命令。

1. 只读核对运行根的 `node.json` 和 `last_launch.json`，确认主机、完整 GPU UUID 集合、boot ID、解释器，以及目标机与代码机确为不同机器。机器或 GPU 集合改变时重新确认授权并使用独立运行根。
2. 间隔数秒读取两次 `cpu/queue/worker-status.json` 和 `gpu/queue/worker-status.json`。各队列两次记录须 PID 稳定、主机和解释器匹配、状态在线、`updated_at` 足够新且递增。仅凭主机名或 online 字段无法确认身份和存活。
3. 确认队列目录已存在后再用客户端查看两个队列的任务。即使 `list` 也可能创建目录，禁止猜路径试探。健康 worker 直接复用。
4. 通过 CPU 队列在目标机预检实际 boot ID、共享项目路径和权限、工具版本、依赖、磁盘、内存、负载及 GPU 占用。只使用已获授权的资源，避免影响其他任务。
5. CPU 和存储工作走 `$R/cpu/queue`，保持 CUDA 屏蔽。需要 GPU 的计算或渲染走 `$R/gpu/queue`，显式指定获准的完整 GPU UUID。两个队列各自串行，彼此共享机器资源。跨队列任务先确认上游产物就绪，避免并发写入同一 Godot 导入缓存或构建目录。

## 提交、跟踪与故障处理

以下为代码机客户端模板。先将 `R` 设为已核实的运行根，`TASK_TMP` 设为上述临时根下已准备好的独立目录。提交前设置 `QUEUE` 和 `LAUNCHER`，分别指向选定队列和共享项目中的目标机启动脚本绝对路径。

```bash
P=/mnt/gyfs_llm/cchaocchen/gpu_cpu_worker
PROJECT=/mnt/gyfs_llm/cchaocchen/Inpaint-Anything/CSOLdzb_chs3/cscs
export TMPDIR="${TASK_TMP:?}" TMP="$TASK_TMP" TEMP="$TASK_TMP" PYTHONDONTWRITEBYTECODE=1
python3 -B "$P/control.py" --queue "${R:?}/cpu/queue" list
python3 -B "$P/control.py" --queue "$R/gpu/queue" list
```

完成对应检查后按需逐条执行，查询时使用提交返回的任务 ID。

```bash
python3 -B "$P/control.py" --queue "${QUEUE:?}" submit --cwd "$PROJECT" -- /bin/bash "${LAUNCHER:?}"
python3 -B "$P/control.py" --queue "$QUEUE" status "${TASK_ID:?}"
python3 -B "$P/control.py" --queue "$QUEUE" logs "$TASK_ID"
```

- 目标机 Bash 脚本使用 `set -euo pipefail`，重新设置目标机临时目录和缓存，核对预期 boot ID，使用明确的解释器和工具路径。命令保持前台运行，不让子进程脱离 worker。
- 记录任务目的、版本、目标机、运行根、队列、命令、解释器、任务 ID、提交／开始／结束 UTC 时间、退出状态、输出和日志。低频跟踪至完成。共享盘状态短暂不可见时稍后重读，避免重复提交。
- `logs` 只显示末尾 64 KiB。完整日志和状态在 `$QUEUE/runs/$TASK_ID/train.log` 和同目录的 `status.json`。服务日志在 `$R/cpu/worker.log` 和 `$R/gpu/worker.log`。
- 失败先查完整日志、进程与子进程、锁和已有产物。保留现场，禁止删除锁、绑定、任务状态、日志或检查点来绕过检查。仅在获授权后对明确的任务 ID 使用 `stop`。`retry` 只重放原命令，修改参数或续跑时先核实恢复入口，使用可区分的新任务和输出路径。

## CSCS 开发与验收

- 默认在 `cscs/` 内修改。上级目录的原包作为只读参考，保留用户改动、正式资源和历史构建。生成或替换资源先在独立目录验证，再按任务范围切换。
- 按改动范围选择 `tests/` 中的相关测试。构建前核对 [README](README.md)、[导出配置](export_presets.cfg) 和 [Windows 构建脚本](tools/build_windows.ps1)。`编译CSCS.bat` 是 Windows 入口，仅在获准且环境匹配的目标机使用。历史无界面测试版本不能直接作为发布版本依据。
- 分开报告排队、运行、退出成功、资源校验、Godot 无界面测试、Windows 实机试玩及画面复核。注明实际版本、场景、抽检范围和未验证项。无界面脚本耗时不能代表实机帧率或输入延迟。
- 不把凭据写入脚本、命令记录、日志或文档。未经用户授权，不向外部服务上传素材、不发布成果、不自动提交或推送 Git。交付时列出实际改动、结果路径和遗留问题。

## UE5 角色动画

- 新增角色、重烘焙或修复通用动作时，默认让所有兼容角色继承现有修复，无需用户逐次指定。沿用 [共享烘焙流程](UE5_demo/README.md)，按骨架、蒙皮和鞋底实测适配，检查肩部联动、握枪、脚踝与接地。新角色遇到骨架或网格差异时主动排查适配，说明未通过的项目。
- 通用修复放在共同的动作处理路径，覆盖普通动作和环拍，按动作与支撑状态决定是否启用。保留角色专属动作和移动、跳跃的原有自由度。验证新角色并回归已有角色，区分离线动画检查和 UE 实际渲染。
