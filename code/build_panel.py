from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from config import END_YEAR, FINAL, INTERMEDIATE, START_YEAR
from load_sources import COUNTRY_BY_ISO, ISO3S, YEARS, build_crosswalk, load_barro_lee, load_mpd, load_polity, load_pwt, load_ucdp, load_vdem, load_wdi

PERIODS = []
for start in range(START_YEAR, 2020, 5):
    end = min(start + 4, END_YEAR)
    PERIODS.append((start, end, f"{start}-{end}"))
PERIODS.append((2020, END_YEAR, f"2020-{END_YEAR}"))


def build_annual(crosswalk: pd.DataFrame) -> pd.DataFrame:
    grid = pd.MultiIndex.from_product([ISO3S, YEARS], names=["iso3", "year"]).to_frame(index=False)
    data = grid.merge(crosswalk, on="iso3", how="left")
    for frame in [load_wdi(), load_mpd(), load_pwt(), load_barro_lee(), load_vdem(), load_polity(), load_ucdp()]:
        data = data.merge(frame, on=["iso3", "year"], how="left")
    data = data.sort_values(["iso3", "year"]).reset_index(drop=True)

    data["gdp_pc_primary"] = data["gdp_pc_mpd"]
    data["gdp_source"] = np.where(data["gdp_pc_mpd"].notna(), "MPD2023", "missing")
    for iso3 in ISO3S:
        mask = data["iso3"] == iso3
        c = data.loc[mask, ["year", "gdp_pc_mpd", "gdp_pc_wdi", "gdp_pc_primary", "gdp_source"]].set_index("year")
        if 2022 in c.index and 2023 in c.index:
            if pd.notna(c.loc[2022, "gdp_pc_mpd"]) and pd.notna(c.loc[2023, "gdp_pc_wdi"]) and pd.notna(c.loc[2022, "gdp_pc_wdi"]):
                linked = float(c.loc[2022, "gdp_pc_mpd"] * c.loc[2023, "gdp_pc_wdi"] / c.loc[2022, "gdp_pc_wdi"])
                data.loc[mask & (data["year"] == 2023), "gdp_pc_primary"] = linked
                data.loc[mask & (data["year"] == 2023), "gdp_source"] = "MPD2023+WDI2023growth"
        fallback = mask & data["gdp_pc_primary"].isna() & data["gdp_pc_wdi"].notna()
        data.loc[fallback, "gdp_pc_primary"] = data.loc[fallback, "gdp_pc_wdi"]
        data.loc[fallback, "gdp_source"] = "WDI"

    data["gdp_source_switch"] = 0
    for iso3 in ISO3S:
        idx = data.index[data["iso3"] == iso3].tolist()
        previous = None
        for i in idx:
            current = data.at[i, "gdp_source"]
            if previous is not None and current != previous and current != "missing" and previous != "missing":
                data.at[i, "gdp_source_switch"] = 1
            previous = current

    data["gdp_pc_growth_wdi"] = np.nan
    data["gdp_growth"] = np.nan
    for iso3 in ISO3S:
        idx = data.index[data["iso3"] == iso3].tolist()
        for previous, current in zip(idx[:-1], idx[1:]):
            if data.at[previous, "year"] + 1 != data.at[current, "year"]:
                continue
            if pd.notna(data.at[previous, "gdp_pc_wdi"]) and pd.notna(data.at[current, "gdp_pc_wdi"]):
                data.at[current, "gdp_pc_growth_wdi"] = 100 * math.log(data.at[current, "gdp_pc_wdi"] / data.at[previous, "gdp_pc_wdi"])
            if pd.notna(data.at[previous, "gdp_wdi"]) and pd.notna(data.at[current, "gdp_wdi"]):
                data.at[current, "gdp_growth"] = 100 * math.log(data.at[current, "gdp_wdi"] / data.at[previous, "gdp_wdi"])

    data["gdp_pc_growth"] = data["gdp_pc_growth_wdi"]
    for iso3 in ISO3S:
        idx = data.index[data["iso3"] == iso3].tolist()
        for previous, current in zip(idx[:-1], idx[1:]):
            if data.at[previous, "year"] + 1 != data.at[current, "year"]:
                continue
            source_current = data.at[current, "gdp_source"]
            source_previous = data.at[previous, "gdp_source"]
            same_source = source_current == source_previous or {source_current, source_previous} <= {"MPD2023", "MPD2023+WDI2023growth"}
            if same_source and pd.notna(data.at[previous, "gdp_pc_primary"]) and pd.notna(data.at[current, "gdp_pc_primary"]):
                data.at[current, "gdp_pc_growth"] = 100 * math.log(data.at[current, "gdp_pc_primary"] / data.at[previous, "gdp_pc_primary"])

    data["pop_growth"] = data["pop_growth_wdi"]
    data["log_gdp_pc"] = np.log(data["gdp_pc_primary"].where(data["gdp_pc_primary"] > 0))
    data["battle_deaths_per_100k"] = np.where(
        data["battle_deaths"].notna() & data["pop"].notna() & (data["pop"] > 0),
        100000 * data["battle_deaths"] / data["pop"],
        np.nan,
    )
    data["border_break"] = 0
    data.loc[(data["iso3"] == "DEU") & (data["year"] == 1990), "border_break"] = 1
    data.loc[(data["iso3"] == "RUS") & (data["year"] == 1991), "border_break"] = 1
    data["period5"] = pd.NA
    for start, end, label in PERIODS:
        data.loc[data["year"].between(start, end), "period5"] = label
    for column in ["region_wb", "income_group_wb", "legal_origin", "colonial_origin", "gdp_source"]:
        data[column] = data[column].fillna("")
    data.to_csv(INTERMEDIATE / "annual_preliminary.csv", index=False)
    return data

MEAN_VARIABLES = [
    "gdp_pc_primary", "gdp_pc_wdi", "gdp_wdi", "pop", "gfcf_pct_gdp", "gov_cons_pct_gdp",
    "trade_pct_gdp", "fdi_pct_gdp", "inflation_pct", "resource_rents_pct_gdp",
    "agri_pct_gdp", "industry_pct_gdp", "services_pct_gdp", "urban_pct",
    "credit_priv_pct_gdp", "edu_exp_pct_gdp", "enroll_primary", "enroll_secondary",
    "enroll_tertiary", "rd_exp_pct_gdp", "hc_pwt", "school_years", "vdem_polyarchy",
    "vdem_libdem", "vdem_rulelaw", "vdem_corruption", "vdem_legcon", "polity2",
    "conflict_incidence", "conflict_intensity", "battle_deaths", "battle_deaths_per_100k",
]


def aggregate_five_year(annual: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for iso3 in ISO3S:
        for start, end, label in PERIODS:
            subset = annual[(annual["iso3"] == iso3) & annual["year"].between(start, end)].sort_values("year")
            if subset.empty:
                continue
            row: dict[str, Any] = {
                "iso3": iso3,
                "country": COUNTRY_BY_ISO[iso3]["country"],
                "period5": label,
                "year_start": start,
                "year_end": end,
                "n_years": len(subset),
                "border_break": int(subset["border_break"].max()),
                "region_wb": str(subset["region_wb"].iloc[0]),
                "income_group_wb": str(subset["income_group_wb"].iloc[0]),
                "legal_origin": str(subset["legal_origin"].iloc[0]),
                "colonial_origin": str(subset["colonial_origin"].iloc[0]),
                "abs_latitude": float(subset["abs_latitude"].iloc[0]) if pd.notna(subset["abs_latitude"].iloc[0]) else np.nan,
                "landlocked": float(subset["landlocked"].iloc[0]) if pd.notna(subset["landlocked"].iloc[0]) else np.nan,
            }
            for variable in MEAN_VARIABLES:
                series = pd.to_numeric(subset[variable], errors="coerce")
                observed = int(series.notna().sum())
                required = 1 if variable == "school_years" else 3
                row[f"n_obs_{variable}"] = observed
                row[variable] = float(series.mean()) if observed >= required else np.nan
            first = subset.dropna(subset=["gdp_pc_primary"])
            if len(first) >= 2:
                span = int(first["year"].iloc[-1] - first["year"].iloc[0])
                if span >= 3:
                    row["gdp_pc_growth"] = 100 * math.log(first["gdp_pc_primary"].iloc[-1] / first["gdp_pc_primary"].iloc[0]) / span
                    row["gdp_pc_growth_span"] = span
                else:
                    row["gdp_pc_growth"] = np.nan
                    row["gdp_pc_growth_span"] = span
            else:
                row["gdp_pc_growth"] = np.nan
                row["gdp_pc_growth_span"] = np.nan
            first_gdp = subset.dropna(subset=["gdp_wdi"])
            if len(first_gdp) >= 2:
                span = int(first_gdp["year"].iloc[-1] - first_gdp["year"].iloc[0])
                row["gdp_growth"] = 100 * math.log(first_gdp["gdp_wdi"].iloc[-1] / first_gdp["gdp_wdi"].iloc[0]) / span if span > 0 else np.nan
            else:
                row["gdp_growth"] = np.nan
            row["coverage_gdp_pc"] = subset["gdp_pc_primary"].notna().mean()
            core = subset[["gdp_pc_primary", "gfcf_pct_gdp", "trade_pct_gdp", "hc_pwt", "vdem_polyarchy"]]
            row["coverage_core"] = core.notna().mean(axis=1).mean()
            rows.append(row)
    return pd.DataFrame(rows).sort_values(["iso3", "year_start"]).reset_index(drop=True)


ANNUAL_COLUMNS = [
    "iso3", "country", "year", "period5", "region_wb", "income_group_wb", "sovereign", "pilot_country",
    "border_break", "gdp_pc_primary", "gdp_pc_mpd", "gdp_pc_wdi", "gdp_wdi", "gdp_pc_growth",
    "gdp_pc_growth_wdi", "gdp_growth", "pop", "pop_growth", "gfcf_pct_gdp", "gov_cons_pct_gdp",
    "trade_pct_gdp", "fdi_pct_gdp", "inflation_pct", "resource_rents_pct_gdp", "agri_pct_gdp",
    "industry_pct_gdp", "services_pct_gdp", "urban_pct", "credit_priv_pct_gdp", "edu_exp_pct_gdp",
    "enroll_primary", "enroll_secondary", "enroll_tertiary", "rd_exp_pct_gdp", "hc_pwt", "school_years",
    "vdem_polyarchy", "vdem_libdem", "vdem_rulelaw", "vdem_corruption", "vdem_legcon", "polity2",
    "conflict_incidence", "conflict_intensity", "battle_deaths", "battle_deaths_per_100k",
    "abs_latitude", "landlocked", "legal_origin", "colonial_origin", "gdp_source", "gdp_source_switch",
    "log_gdp_pc",
]
FIVE_COLUMNS = [
    "iso3", "country", "period5", "year_start", "year_end", "n_years", "region_wb", "income_group_wb",
    "legal_origin", "colonial_origin", "border_break", "gdp_pc_primary", "gdp_pc_growth", "gdp_pc_growth_span",
    "gdp_pc_wdi", "gdp_wdi", "gdp_growth", "pop", "gfcf_pct_gdp", "gov_cons_pct_gdp", "trade_pct_gdp",
    "fdi_pct_gdp", "inflation_pct", "resource_rents_pct_gdp", "agri_pct_gdp", "industry_pct_gdp",
    "services_pct_gdp", "urban_pct", "credit_priv_pct_gdp", "edu_exp_pct_gdp", "enroll_primary",
    "enroll_secondary", "enroll_tertiary", "rd_exp_pct_gdp", "hc_pwt", "school_years", "vdem_polyarchy",
    "vdem_libdem", "vdem_rulelaw", "vdem_corruption", "vdem_legcon", "polity2", "conflict_incidence",
    "conflict_intensity", "battle_deaths", "battle_deaths_per_100k", "abs_latitude", "landlocked",
    "coverage_gdp_pc", "coverage_core",
]


def main() -> None:
    crosswalk = build_crosswalk()
    annual = build_annual(crosswalk)
    five = aggregate_five_year(annual)
    annual_out = annual[ANNUAL_COLUMNS].copy()
    five_out = five[FIVE_COLUMNS].copy()
    annual_out.to_csv(FINAL / "analysis_country_year.csv", index=False)
    five_out.to_csv(FINAL / "analysis_country_5year.csv", index=False)
    annual_out.to_stata(FINAL / "analysis_country_year.dta", write_index=False, version=118)
    five_out.to_stata(FINAL / "analysis_country_5year.dta", write_index=False, version=118)
    print(f"annual rows: {len(annual_out)}")
    print(f"five-year rows: {len(five_out)}")
    print(f"final data: {FINAL}")


if __name__ == "__main__":
    main()