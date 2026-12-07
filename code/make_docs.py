from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from config import DOCS, END_YEAR, FINAL, LOGS, START_YEAR
from build_panel import ANNUAL_COLUMNS, FIVE_COLUMNS


def variable_dictionary() -> pd.DataFrame:
    rows = [
        ("iso3", "国家代码", "ISO 3166-1 alpha-3", "", "Crosswalk", "标识变量", "年度/五年"),
        ("country", "国家名称", "英文简称", "", "Crosswalk", "标识变量", "年度/五年"),
        ("year", "年份", "1950—2023", "year", "Crosswalk", "标识变量", "年度"),
        ("period5", "五年区间", "非重叠五年区间", "", "Constructed", "标识变量", "年度/五年"),
        ("gdp_pc_primary", "人均GDP主序列", "MPD 2011年国际元；2023年按WDI增长率链接", "constant 2011 intl. $", "MPD2023; WDI", "主序列", "年度/五年"),
        ("gdp_pc_growth", "人均GDP增长率", "100×Δln(实际人均GDP)", "annual %", "Constructed", "主要因变量", "年度/五年"),
        ("gdp_pc_wdi", "WDI人均GDP", "2015年不变价美元", "constant 2015 US$", "WDI", "稳健性序列", "年度/五年"),
        ("gdp_wdi", "WDI实际GDP", "2015年不变价美元", "constant 2015 US$", "WDI", "总量序列", "年度/五年"),
        ("gdp_growth", "实际GDP增长率", "100×Δln(实际GDP)", "annual %", "WDI", "总量增长", "年度/五年"),
        ("pop", "总人口", "年中人口", "persons", "WDI", "规模变量", "年度/五年"),
        ("pop_growth", "人口增长率", "WDI人口年增长率", "annual %", "WDI", "人口增长", "年度/五年"),
        ("gfcf_pct_gdp", "资本形成率", "固定资本形成总额占GDP比重", "% GDP", "WDI", "投资", "年度/五年"),
        ("gov_cons_pct_gdp", "政府消费率", "一般政府最终消费支出占GDP比重", "% GDP", "WDI", "政府规模", "年度/五年"),
        ("trade_pct_gdp", "贸易开放度", "进出口总额占GDP比重", "% GDP", "WDI", "开放度", "年度/五年"),
        ("fdi_pct_gdp", "FDI流入", "FDI净流入占GDP比重", "% GDP", "WDI", "外部资本", "年度/五年"),
        ("inflation_pct", "通货膨胀率", "消费者价格指数年增长率", "annual %", "WDI", "宏观稳定", "年度/五年"),
        ("resource_rents_pct_gdp", "自然资源租金", "自然资源租金占GDP比重", "% GDP", "WDI", "资源依赖", "年度/五年"),
        ("agri_pct_gdp", "农业增加值占比", "农业增加值占GDP比重", "% GDP", "WDI", "结构转型", "年度/五年"),
        ("industry_pct_gdp", "工业增加值占比", "工业增加值占GDP比重", "% GDP", "WDI", "结构转型", "年度/五年"),
        ("services_pct_gdp", "服务业增加值占比", "服务业增加值占GDP比重", "% GDP", "WDI", "结构转型", "年度/五年"),
        ("urban_pct", "城市化率", "城镇人口占总人口比重", "%", "WDI", "结构转型", "年度/五年"),
        ("credit_priv_pct_gdp", "私人部门信贷", "金融机构对私人部门国内信贷占GDP比重", "% GDP", "WDI", "金融发展", "年度/五年"),
        ("edu_exp_pct_gdp", "教育支出", "政府教育支出占GDP比重", "% GDP", "WDI", "人力资本投入", "年度/五年"),
        ("enroll_primary", "小学毛入学率", "小学毛入学率", "%", "WDI", "教育流量", "年度/五年"),
        ("enroll_secondary", "中学毛入学率", "中学毛入学率", "%", "WDI", "教育流量", "年度/五年"),
        ("enroll_tertiary", "高等教育毛入学率", "高等教育毛入学率", "%", "WDI", "教育流量", "年度/五年"),
        ("rd_exp_pct_gdp", "研发支出", "研发支出占GDP比重", "% GDP", "WDI", "创新", "年度/五年"),
        ("hc_pwt", "PWT人力资本指数", "基于教育年限和回报率的人力资本指数", "index", "PWT 10.01", "主人力资本指标", "年度/五年"),
        ("school_years", "平均受教育年限", "15岁以上人口平均受教育年限", "years", "Barro-Lee 2013", "稳健性人力资本指标", "年度/五年"),
        ("vdem_polyarchy", "选举民主指数", "V-Dem electoral democracy index", "0—1", "V-Dem v16", "主制度指标", "年度/五年"),
        ("vdem_libdem", "自由民主指数", "V-Dem liberal democracy index", "0—1", "V-Dem v16", "制度稳健性", "年度/五年"),
        ("vdem_rulelaw", "法治指数", "V-Dem rule of law index", "0—1", "V-Dem v16", "制度质量", "年度/五年"),
        ("vdem_corruption", "腐败指数", "V-Dem political corruption index", "0—1", "V-Dem v16", "制度质量", "年度/五年"),
        ("vdem_legcon", "立法约束指数", "V-Dem legislative constraints on the executive", "0—1", "V-Dem v16", "行政约束", "年度/五年"),
        ("polity2", "Polity2", "Polity5政体评分", "-10—10", "Polity5", "制度稳健性", "年度/五年"),
        ("conflict_incidence", "武装冲突发生率", "UCDP/PRIO ACD冲突是否发生", "0/1", "UCDP ACD 26.1", "冲突暴露", "年度/五年"),
        ("conflict_intensity", "冲突强度", "UCDP冲突强度等级", "1/2", "UCDP ACD 26.1", "冲突强度", "年度/五年"),
        ("battle_deaths", "战斗死亡人数", "UCDP battle-related deaths best estimate", "persons", "UCDP BRD 26.1", "冲突代价", "年度/五年"),
        ("battle_deaths_per_100k", "每十万人战斗死亡", "战斗死亡人数/人口×100000", "per 100k", "Constructed", "标准化冲突代价", "年度/五年"),
        ("abs_latitude", "绝对纬度", "首都纬度绝对值", "degrees", "CEPII GeoDist", "地理", "年度/五年"),
        ("landlocked", "是否内陆国", "CEPII landlocked", "0/1", "CEPII GeoDist", "地理", "年度/五年"),
        ("region_wb", "世界银行地区", "World Bank region", "", "World Bank", "地区分类", "年度/五年"),
        ("income_group_wb", "收入组", "World Bank income group", "", "World Bank", "收入分类", "年度/五年"),
        ("legal_origin", "法律起源", "La Porta et al. legal origin", "", "Manual crosswalk based on La Porta et al.", "长期结构因素", "年度/五年"),
        ("colonial_origin", "殖民历史", "殖民宗主国或独立前政治状态", "", "Manual crosswalk; CEPII/QoG cross-check", "长期结构因素", "年度/五年"),
        ("border_break", "边界断点", "统一/苏联解体等政治边界变化", "0/1", "Constructed", "避免跨制度断裂解释", "年度/五年"),
        ("gdp_source", "GDP来源", "该国家—年份GDP主序列来源", "", "Constructed", "来源追踪", "年度"),
        ("gdp_source_switch", "GDP来源切换", "相邻年份主序列来源是否切换", "0/1", "Constructed", "避免来源切换造成增长伪影", "年度"),
        ("coverage_gdp_pc", "GDP覆盖率", "五年区间内人均GDP非缺失比例", "0—1", "Constructed", "数据质量", "五年"),
        ("coverage_core", "核心变量覆盖率", "五年区间内核心变量平均非缺失比例", "0—1", "Constructed", "数据质量", "五年"),
    ]
    return pd.DataFrame(rows, columns=["variable", "label_cn", "definition", "unit", "source", "role", "level"])


def source_catalog() -> pd.DataFrame:
    rows = [
        ("Maddison Project Database 2023", "Groningen Growth and Development Centre", "MPD2023", "https://www.rug.nl/ggdc/historicaldevelopment/maddison/releases/maddison-project-database-2023", "raw/maddison/mpd2023_web.xlsx", "CC BY 4.0; cite MPD 2023", "人均GDP长期序列"),
        ("Penn World Table 10.01", "Groningen Growth and Development Centre", "10.01", "https://www.rug.nl/ggdc/productivity/pwt/pwt-releases/pwt1001", "raw/pwt/pwt1001.xlsx", "CC BY 4.0; cite Feenstra et al.", "PWT人力资本指数"),
        ("World Development Indicators", "World Bank", "API snapshot 2026-12-07", "https://api.worldbank.org/v2/", "raw/wdi/", "CC BY 4.0", "宏观、人口、教育、结构变量"),
        ("V-Dem Country-Year Dataset", "V-Dem Institute", "v16", "https://github.com/vdeminstitute/vdemdata", "raw/vdem/vdemdata_16.0.tar.gz", "CC BY-SA 4.0", "制度变量"),
        ("Polity5", "Center for Systemic Peace", "p5v2018", "https://www.systemicpeace.org/inscr/p5v2018.xls", "raw/polity5/p5v2018.xls", "Research use; cite Polity5", "制度稳健性"),
        ("Barro-Lee Educational Attainment Dataset", "Barro and Lee", "2013 v2.2", "https://barrolee.github.io/BarroLeeDataSet/Data.html", "raw/barro_lee/BL2013_MF1599_v2.2.csv", "Research use; cite Barro and Lee", "平均受教育年限"),
        ("UCDP/PRIO Armed Conflict Dataset", "Uppsala Conflict Data Program", "26.1", "https://ucdp.uu.se/downloads/", "raw/ucdp/ucdp-prio-acd-261-csv.zip", "CC BY 4.0; cite UCDP", "冲突发生率与强度"),
        ("UCDP Battle-Related Deaths Dataset", "Uppsala Conflict Data Program", "26.1", "https://ucdp.uu.se/downloads/", "raw/ucdp/ucdp-brd-conf-261-csv.zip", "CC BY 4.0; cite UCDP", "战斗死亡人数"),
        ("CEPII GeoDist", "CEPII", "geo_cepii", "https://www.cepii.fr/distance/geo_cepii.xls", "raw/cepii/geo_cepii.xls", "Open research use; cite CEPII", "纬度、内陆国、地区"),
        ("Quality of Government Basic Dataset", "University of Gothenburg", "Jan 2024", "https://www.qogdata.pol.gu.se/data/", "raw/qog/qog_bas_ts_jan24.csv", "CC BY 4.0; verify before redistribution", "殖民历史交叉核对"),
    ]
    catalog = pd.DataFrame(rows, columns=["source", "provider", "version", "download_url", "local_path", "license_note", "variables"])
    catalog["retrieved_at_utc"] = datetime.now(timezone.utc).isoformat()
    return catalog


def validation(annual: pd.DataFrame, five: pd.DataFrame) -> pd.DataFrame:
    checks = []
    def add(name, passed, details):
        checks.append({"check": name, "passed": bool(passed), "details": details})
    add("annual_key_unique", not annual.duplicated(["iso3", "year"]).any(), "iso3+year must be unique")
    add("five_year_key_unique", not five.duplicated(["iso3", "period5"]).any(), "iso3+period5 must be unique")
    add("pilot_country_count", annual["iso3"].nunique() == 15, f"observed={annual['iso3'].nunique()}")
    add("year_range_annual", annual["year"].min() == START_YEAR and annual["year"].max() == END_YEAR, f"observed={annual['year'].min()}-{annual['year'].max()}")
    add("crosswalk_complete", annual[["region_wb", "income_group_wb", "legal_origin", "colonial_origin"]].notna().all().all(), "region, income group, legal origin, colonial origin should be present")
    gdp_cov = annual.loc[annual["year"].between(1960, 2022), "gdp_pc_primary"].notna().mean()
    core_cols = ["gdp_pc_primary", "gfcf_pct_gdp", "trade_pct_gdp", "hc_pwt", "vdem_polyarchy"]
    core_cov = annual.loc[annual["year"].between(1960, 2019), core_cols].notna().mean(axis=1).mean()
    add("gdp_pc_coverage_1960_2022", gdp_cov >= 0.90, f"coverage={gdp_cov:.3f}; required>=0.90")
    add("core_coverage_1960_2019", core_cov >= 0.80, f"coverage={core_cov:.3f}; required>=0.80")
    add("conflict_coverage", annual["conflict_incidence"].notna().mean() >= 0.85, f"coverage={annual['conflict_incidence'].notna().mean():.3f}; required>=0.85")
    add("gdp_source_traceable", annual["gdp_pc_primary"].isna().sum() == 0 or annual.loc[annual["gdp_pc_primary"].notna(), "gdp_source"].notna().all(), "all GDP observations should carry a source")
    add("five_year_growth_reconstructable", five["gdp_pc_growth"].notna().sum() > 0, "at least some five-year growth rates should be calculated")
    return pd.DataFrame(checks)


def describe_frame(df: pd.DataFrame, variables: list[str]) -> pd.DataFrame:
    rows = []
    for variable in variables:
        if variable not in df.columns:
            continue
        series = pd.to_numeric(df[variable], errors="coerce")
        rows.append({
            "variable": variable,
            "count": int(series.notna().sum()),
            "missing": int(series.isna().sum()),
            "mean": series.mean(),
            "sd": series.std(),
            "min": series.min(),
            "p25": series.quantile(0.25),
            "median": series.median(),
            "p75": series.quantile(0.75),
            "max": series.max(),
        })
    return pd.DataFrame(rows)

def main() -> None:
    annual = pd.read_csv(FINAL / "analysis_country_year.csv")
    five = pd.read_csv(FINAL / "analysis_country_5year.csv")
    variable_dictionary().to_csv(DOCS / "variable_dictionary.csv", index=False)
    source_catalog().to_csv(DOCS / "source_inventory.csv", index=False)
    variable_dictionary().to_excel(DOCS / "variable_dictionary.xlsx", index=False, engine="openpyxl")
    source_catalog().to_excel(DOCS / "source_inventory.xlsx", index=False, engine="openpyxl")
    validation(annual, five).to_csv(LOGS / "validation_report.csv", index=False)
    coverage = annual[ANNUAL_COLUMNS].notna().mean().reset_index()
    coverage.columns = ["variable", "coverage_ratio"]
    coverage.to_csv(LOGS / "coverage_report.csv", index=False)
    annual[["iso3", "country", "year", "gdp_source", "gdp_source_switch", "gdp_pc_primary", "gdp_pc_growth"]].to_csv(LOGS / "gdp_source_audit.csv", index=False)
    annual[["iso3", "country", "year", "gdp_pc_growth"]].sort_values("gdp_pc_growth").head(25).to_csv(LOGS / "growth_low_outliers.csv", index=False)
    annual[["iso3", "country", "year", "gdp_pc_growth"]].sort_values("gdp_pc_growth", ascending=False).head(25).to_csv(LOGS / "growth_high_outliers.csv", index=False)
    five_coverage = five[FIVE_COLUMNS].notna().mean().reset_index()
    five_coverage.columns = ["variable", "coverage_ratio"]
    five_coverage.to_csv(LOGS / "coverage_report_5year.csv", index=False)
    annual_vars = [
        "gdp_pc_primary", "gdp_pc_growth", "gdp_growth", "pop_growth", "gfcf_pct_gdp",
        "gov_cons_pct_gdp", "trade_pct_gdp", "fdi_pct_gdp", "inflation_pct",
        "resource_rents_pct_gdp", "urban_pct", "credit_priv_pct_gdp", "hc_pwt",
        "school_years", "vdem_polyarchy", "vdem_libdem", "vdem_rulelaw", "vdem_corruption",
        "vdem_legcon", "polity2", "conflict_incidence", "battle_deaths_per_100k",
    ]
    five_vars = annual_vars + ["coverage_gdp_pc", "coverage_core"]
    describe_frame(annual, annual_vars).to_csv(LOGS / "descriptives_annual.csv", index=False)
    describe_frame(five, five_vars).to_csv(LOGS / "descriptives_5year.csv", index=False)
    print(f"docs written to {DOCS}")


if __name__ == "__main__":
    main()