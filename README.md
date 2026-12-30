# forceband-repro-ci

在 **GitHub Actions 的公共云端运行器（ubuntu-latest，4 vCPU，仅 CPU）** 上，从 GitHub 重新克隆官方仓库
[`Bottle101/ForceBand`](https://github.com/Bottle101/ForceBand)（含 Git LFS 权重与数据），独立重跑 EMG2Force 的两项推理评测：

| 步骤 | 内容 | 输入 |
|---|---|---|
| E1 | 验证集复跑（官方权重，teacher-forced） | `data/val/*.h5`（7 个 120 s 会话，84 个 10 s 窗口） |
| E2 | 留出演示集零样本评测 | `data/demos/demo_36…93.hdf5`（58 个会话） |

然后把结果与官方仓库自带的参考指标 CSV（`results/reference/teacher_forced/overall_metrics.csv`）逐项比对，
并打印到本次运行的 Summary 里。工作流定义见 `.github/workflows/repro.yml`，比对脚本为 `verify_reference.py`。

## 怎么触发

- 推送到 `main` 自动触发；或在 **Actions → ForceBand EMG2Force reproduction → Run workflow** 手动触发。

## 预期结果（与本地 RTX 5060 复现一致）

- E1：Mean MAE 17.633 / RMSE 39.853 / R² 0.453 / Pearson r 0.698（传感器单位，÷18 ≈ N）
- E2（零样本）：Mean MAE 46.02、RMSE 59.29；驱动三指（拇指/食指/中指）r 0.589、R² −4.94（对应官方 README 的 46.0 / 59.3 / 0.59 / −4.94）

## 说明

- 免费 GitHub 托管运行器没有 GPU，因此这里只重跑**推理评测**；需要 GPU 的校准微调（E3）、消融（E5）等在本地 RTX 5060 笔记本上完成。
- 运行时间：克隆 + 装依赖约 3–5 分钟，E1 与 E2 在 4 vCPU 上各约数分钟。
- 产物：每次运行会在 Artifacts 里上传 `forceband-cpu-eval-results`（指标 CSV、散点图、`summary.md`）。