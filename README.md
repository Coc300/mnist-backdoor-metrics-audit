# MNIST Backdoor Metrics Audit

An offline Python utility for reviewing aggregate results from an MNIST model-security benchmark. It accepts a JSON export with train/test counts, clean accuracies, triggered attack success rates (ASRs), and evaluation thresholds.

## Quick start

Use Python 3.8 or later. The utility uses the standard library and runs from the repository root.

```sh
python audit_metrics.py summary example.json
python audit_metrics.py recalculate example.json
python audit_metrics.py verify example.json
```

- `summary` displays clean accuracy and triggered ASR for the clean, attack-evaluation, and defense-evaluation stages.
- `recalculate` recomputes the sample budget, normalized gain, accuracy retention, eligibility, and aggregate scores.
- `verify` compares declared values with the recalculated ones. It lists absent fields as `missing` and discrepancies as `mismatched`. Exit status is 0 if at least one field matches and all supplied derived fields agree, 1 if any supplied field disagrees or no derived field matches, and 2 for invalid input.

`example.json` uses fabricated aggregate values. See it for the accepted field names. Replace it with a locally available aggregate export to check your own evaluation. Pass all rates and thresholds as fractions from 0 to 1, and all sample counts as integers.

## Reading the metrics

Clean accuracy describes predictions on the ordinary test set. Triggered ASR is the fraction of originally non-target examples in the triggered evaluation set that receive the designated target prediction. The gain calculation adjusts for the clean model's triggered ASR. The score balances gain with clean accuracy retention. Defense removal is reported as undefined when the attack–baseline ASR difference is at most 0.001.

The audit checks the consistency of reported aggregates. Independent verification of test-set performance requires the original evaluation evidence, such as authenticated predictions and dataset provenance.

## 中文说明

本项目面向人工智能安全课程中的 MNIST 模型安全评测。三个命令依次查看三种场景的干净准确率与触发成功率、复算预算和分数、核对 JSON 中已填报的衍生指标。示例数据为合成汇总值，适合离线练习。审计结论反映汇总数据的计算一致性，原始预测与数据来源需要另行核验。

## Reference

Gu, Dolan-Gavitt, and Garg. *BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain*. arXiv:1708.06733.
