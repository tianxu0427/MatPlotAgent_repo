<div align="center">

<img src="assets/title.png" alt="MatPlotAgent" width="500">

**MatPlotAgent: Enhancing Scientific Data Visualization with LLMs**

</div>

# Quick Start

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置

默认已配置阿里云（DashScope），无需额外修改配置文件。

如需修改模型或 API 配置，请编辑 [agents/config/openai.py](agents/config/openai.py)。

## 运行完整评估

使用 `run_full_evaluation.py` 一键完成生成、评估和分数统计：

```bash
python run_full_evaluation.py --workspace ./result
```

### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--workspace` | 结果保存目录 | `./result` |
| `--start` | 起始 benchmark id | `1` |
| `--end` | 结束 benchmark id | 全量 |
| `--ids` | 指定 id，如 `1,3,5-8` | - |
| `--visual_refine` | 是否启用视觉优化（true/false） | `true` |
| `--skip_generation` | 跳过生成，仅运行评估 | - |
| `--skip_eval` | 跳过评估，仅运行生成 | - |
| `--rerun_existing` | 重新生成已存在的结果 | - |

