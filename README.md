# Historical Growth Determinants Database

本项目构建 1950—2023 年跨国经济增长决定因素的试点数据库，覆盖 15 个主权国家。主因变量为实际人均 GDP 增长率，数据组织为年度面板和非重叠五年面板，使用 Stata 17+ 进行最终管理与验证。

## 路径与安装位置

- 项目根目录：`D:\CodexData\Projects\HistoricalGrowth`
- 统一用户级缓存/安装目录：`D:\CodexData`
- 当前数据、代码、中间文件、最终文件均位于 D 盘，不占用 C 盘项目目录。
- Codex 桌面应用本体和 Windows 系统组件仍由 Windows 安装在 C 盘，无法安全整体迁移。

## 数据范围

- 国家：美国、墨西哥、巴西、阿根廷、英国、德国、俄罗斯、土耳其、中国、日本、韩国、印度、印度尼西亚、尼日利亚、南非。
- 时间：1950—2023。
- 国家—年份观测：1,110。
- 国家—五年区间观测：225。
- 主权国家口径；历史继承国从独立后年份开始，不将苏联等联邦总量拆分给继承国。
- 德国统一设置 `border_break=1`（1990），俄罗斯苏联解体设置 `border_break=1`（1991）。

## 主要输出

- `final/analysis_country_year.csv`
- `final/analysis_country_year.dta`
- `final/analysis_country_5year.csv`
- `final/analysis_country_5year.dta`
- `docs/variable_dictionary.csv` 与 `docs/variable_dictionary.xlsx`
- `docs/source_inventory.csv` 与 `docs/source_inventory.xlsx`
- `logs/validation_report.csv`
- `logs/coverage_report.csv`、`logs/coverage_report_5year.csv`
- `logs/descriptives_annual.csv`、`logs/descriptives_5year.csv`
- `logs/growth_low_outliers.csv`、`logs/growth_high_outliers.csv`

## 数据来源

- Maddison Project Database 2023：人均 GDP 长期主序列。
- World Bank WDI：GDP、人口、投资、贸易、通胀、教育、结构变量，以及 2023 年 GDP 链接。
- Penn World Table 10.01：人力资本指数。
- Barro-Lee 2013 v2.2：平均受教育年限。
- V-Dem v16：民主、法治、腐败和行政约束。
- Polity5：制度稳健性变量。
- UCDP/PRIO ACD 26.1 与 UCDP BRD 26.1：冲突发生、强度和战斗死亡。
- CEPII GeoDist：纬度、内陆国和地理分类。
- World Bank country metadata：地区与收入组。
- QoG Basic Dataset（Jan 2024）：殖民历史交叉核对。

## 关键口径

- 人均 GDP 主序列：1950—2022 使用 MPD 2023；2023 用 WDI 增长率链接。MPD 缺失时使用 WDI，并保留来源标记。
- 年度增长：`100 × Δln(实际人均 GDP)`。
- 五年增长：区间内首末有效年份的年化对数差，要求跨度至少 3 年。
- 五年均值：一般变量至少需要 3 个年度观测；Barro-Lee 五年观测除外。
- 缺失值不插值、不外推。冲突变量仅在 UCDP 覆盖的国家—年份中编码为 0。
- `gdp_source_switch` 标记 GDP 主序列来源切换，避免把来源切换误读为真实增长。

## 复现步骤

在 PowerShell 中运行：

```powershell
cd D:\CodexData\Projects\HistoricalGrowth
powershell -ExecutionPolicy Bypass -File code\run_pipeline.ps1
```

然后在 Stata 17+ 中运行：

```stata
do "D:/CodexData/Projects/HistoricalGrowth/code/00_master.do"
```

`run_pipeline.ps1` 会依次下载 WDI、重建年度和五年面板、生成变量字典和来源清单。Stata 主脚本负责标签、结构验证和描述统计。

## 当前验证结果

- `iso3+year` 和 `iso3+period5` 均唯一。
- 年度数据覆盖 1950—2023，15 国完整。
- 1960—2022 年人均 GDP 覆盖率为 100%。
- 1960—2019 年核心变量平均覆盖率为 93.6%。
- 冲突变量覆盖率为 95.4%。
- 所有 GDP 观测均有来源标记。
- 五年增长率可由年度数据重建。

## 许可与引用

各项数据的许可和引用要求见 `docs/source_inventory.csv`。公开发布或再分发数据前，必须逐项复核许可条款。