# MNIST Backdoor Metrics Audit

**课程角色：攻击方 · Course role: Attacker**

本项目从攻击方视角审计 MNIST 课程评测的汇总指标。攻击方的评测目标是在维持普通样本识别性能的同时，提高指定条件下的目标类别命中率。本仓库的 Python 工具用于查看、复算并核对已有评测结果。

This project audits aggregate results from the attacker’s perspective. The evaluation measures how often inputs under the trigger condition receive the designated target prediction and how well ordinary classification accuracy is retained.

## 攻击方评测结果 / Attack-side benchmark results

| 指标 / Metric | 干净模型 / Clean model | 攻击条件 / Attack condition |
| --- | ---: | ---: |
| 干净准确率 / Clean accuracy | 94.05% | 94.05% |
| 触发成功率 / Triggered ASR | 0.49% | 98.85% |

数据来自课程提供的一轮既有记录。该轮使用了 5.00% 的样本修改预算，攻击方得分为 0.9884，达到 ASR 至少 60% 和干净准确率降幅至多 3 个百分点的资格线。审计工具复算了记录中已填报的 13 个衍生指标，结果一致。

These figures come from one supplied course record. Its reported sample modification rate was 5.00%, and its attacker score was 0.9884. It met the course thresholds of at least 60% triggered ASR and a clean accuracy loss of no more than 3 percentage points. All 13 recorded derived metrics matched the audit. An original injection implementation and a new attack run remain outstanding.

## 指标含义 / Interpreting the metrics

- **触发成功率 / Triggered ASR** measures the proportion of triggered test examples originally outside the target class that receive the target prediction.
- **归一化后门增益 / Normalized backdoor gain** adjusts the observed ASR for the clean model’s ASR.
- **攻击方得分 / Attacker score** multiplies normalized gain by clean accuracy retention. The score accounts for both targeted behavior and ordinary classification.

## 复算与核对 / Run the audit

Use Python 3.8 or later from the repository root. The commands use existing aggregate JSON and run offline with the Python standard library.

```sh
python audit_metrics.py summary example.json
python audit_metrics.py recalculate example.json
python audit_metrics.py verify example.json
```

`summary` displays the recorded accuracies and ASRs. `recalculate` derives the sample budget, eligibility, gain, retention, and scores. `verify` compares declared fields with the recalculated values. It returns 0 when at least one field matches and all supplied derived fields agree, 1 for a discrepancy or no comparable field, and 2 for invalid input.

`example.json` contains fabricated values to demonstrate the format. To audit a course record, replace `example.json` in the commands with the path to a locally available aggregate JSON export. Enter rates as fractions from 0 to 1 and counts as integers. The audit verifies arithmetic consistency. Its inputs are aggregate results.

## 参考文献与许可证 / Reference and license

Gu, Dolan-Gavitt, and Garg. *BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain*. arXiv:1708.06733.

[MIT license](LICENSE)
