# 测试目录

测试按被测领域分组；`scripts/` 下的组对应实验和工具入口。

```text
tests/
├─ core/ planning/ control/ experiments/ simulation/
├─ monitor/ pen_monitor/ exhibition/ exhibition_monitor/
├─ legacy/ integration/ browser/ firmware/
├─ scripts/{analysis,calibration,experiments,operations,planning,legacy,tooling}/
└─ fixtures/plans/            # 从历史运行中冻结的少量输入
```

- 普通领域测试：使用项目完整环境运行。
- `scripts/` 分组：测试分类脚本入口及其导入关系；从仓库根目录执行。
- `browser/`：可选的真正 Chrome 回归测试；找不到 Chrome 时自动跳过。
- `firmware/`：固件逻辑测试和 C++ fakes；可能需要对应工具链。
- `fixtures/plans/`：仅保存测试需要的冻结 plan 输入，来源见
  [`fixtures/plans/README.md`](fixtures/plans/README.md)；不存放新的实验产物。

## 运行

完整项目环境（含 PyQt5、MuJoCo、pytest-qt）：

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
python -m pytest -q
```

PenScope 分模块环境（`.venv-pen-monitor`，含 PySide6）：

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
.\.venv-pen-monitor\Scripts\python.exe -m pytest -q tests\pen_monitor
```

带 GUI 的测试在无显示器环境使用 `QT_QPA_PLATFORM=offscreen`。
`PYTHONPATH=src` 已通过 `pyproject.toml` 的 pytest `pythonpath` 配置注入，无需在
每条命令中重复设置。
