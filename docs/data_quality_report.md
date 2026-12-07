# 数据质量报告

## 当前状态

- 构建日期：2026-12-07
- 国家数：15
- 年度观测：1,110（15 × 74）
- 五年区间观测：225（15 × 15）
- 最终数据：`final/analysis_country_year.dta`、`final/analysis_country_5year.dta`

## 验证结果

| 检查 | 结果 |
|---|---|
| `iso3 + year` 唯一 | 通过 |
| `iso3 + period5` 唯一 | 通过 |
| 国家数 = 15 | 通过 |
| 年度范围 = 1950—2023 | 通过 |
| 国家交叉表结构变量完整 | 通过 |
| 1960—2022 年人均 GDP 覆盖率 ≥ 90% | 通过（100%） |
| 1960—2019 年核心变量平均覆盖率 ≥ 80% | 通过（93.6%） |
| 冲突变量覆盖率 ≥ 85% | 通过（95.4%） |
| 所有 GDP 观测有来源标记 | 通过 |
| 五年增长率可重建 | 通过 |

## 已知限制

- Polity5 的年度覆盖止于 2018 年，2019—2023 年 `polity2` 为空。
- PWT 10.01 的人力资本指数覆盖止于 2019 年，2020—2023 年 `hc_pwt` 为空。
- Barro-Lee 平均受教育年限为五年间隔数据，最后观测年份为 2010 年；年度表中仅在调查年份保留。
- MPD 2023 人均 GDP 覆盖至 2022 年，2023 年使用 WDI 增长率链接；`gdp_source` 记录链接方式。
- UCDP 覆盖范围内未发生冲突的年份编码为 0；未覆盖国家—年份保持缺失，未将缺失误编码为 0。
- 法律起源和殖民历史为人工交叉表，已使用 CEPII 和 QoG 做辅助核对；正式发表前应再次核对原始分类来源。
- 当前未做插值、外推或均值填补。

## 质量文件

- `logs/validation_report.csv`
- `logs/coverage_report.csv`
- `logs/coverage_report_5year.csv`
- `logs/gdp_source_audit.csv`
- `logs/growth_low_outliers.csv`
- `logs/growth_high_outliers.csv`
- `logs/descriptives_annual.csv`
- `logs/descriptives_5year.csv`
- `docs/source_checksums.csv`