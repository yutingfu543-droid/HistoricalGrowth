from __future__ import annotations

import json
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import rdata

from config import END_YEAR, INTERMEDIATE, PILOT_COUNTRIES, RAW, START_YEAR, WDI_INDICATORS

ISO3S = [c["iso3"] for c in PILOT_COUNTRIES]
COUNTRY_BY_ISO = {c["iso3"]: c for c in PILOT_COUNTRIES}
YEARS = list(range(START_YEAR, END_YEAR + 1))


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def ensure_numeric(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    for column in columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
    return df


def clean_polity_values(series: pd.Series) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce")
    return values.mask(values.isin([-66, -77, -88]))


def load_wdi() -> pd.DataFrame:
    frames = []
    for indicator, variable in WDI_INDICATORS.items():
        payload = read_json(RAW / "wdi" / f"{indicator}.json")
        rows = payload[1]
        frame = pd.DataFrame({
            "iso3": [row["countryiso3code"] for row in rows],
            "year": [int(row["date"]) for row in rows],
            variable: [row["value"] for row in rows],
        })
        frames.append(frame)
    result = frames[0]
    for frame in frames[1:]:
        result = result.merge(frame, on=["iso3", "year"], how="outer")
    result = result[result["iso3"].isin(ISO3S)].copy()
    result = ensure_numeric(result, list(WDI_INDICATORS.values()))
    result.to_csv(INTERMEDIATE / "source_wdi_pilot.csv", index=False)
    return result


def load_mpd() -> pd.DataFrame:
    raw = pd.read_excel(RAW / "maddison" / "mpd2023_web.xlsx", sheet_name="GDPpc", header=None, engine="openpyxl")
    iso_row = raw.iloc[2].tolist()
    column_by_iso = {}
    for iso3 in ISO3S:
        matches = [i for i, value in enumerate(iso_row) if str(value).strip() == iso3]
        if matches:
            column_by_iso[iso3] = matches[0]
    data = raw.iloc[3:].copy()
    data = data[pd.to_numeric(data.iloc[:, 0], errors="coerce").notna()]
    lookup = {}
    for _, row in data.iterrows():
        year = int(float(row.iloc[0]))
        if year in YEARS:
            lookup[year] = row
    long = pd.DataFrame({"iso3": np.repeat(ISO3S, len(YEARS)), "year": np.tile(YEARS, len(ISO3S))})
    values = []
    for iso3 in ISO3S:
        col = column_by_iso.get(iso3)
        for year in YEARS:
            row = lookup.get(year)
            values.append(np.nan if row is None or col is None else pd.to_numeric(row.iloc[col], errors="coerce"))
    long["gdp_pc_mpd"] = values
    long.to_csv(INTERMEDIATE / "source_mpd_pilot.csv", index=False)
    return long


def load_pwt() -> pd.DataFrame:
    data = pd.read_excel(RAW / "pwt" / "pwt1001.xlsx", sheet_name="Data", engine="openpyxl")
    data = data[data["countrycode"].isin(ISO3S)][["countrycode", "year", "hc"]].copy()
    data = data.rename(columns={"countrycode": "iso3", "hc": "hc_pwt"})
    data["year"] = pd.to_numeric(data["year"], errors="coerce").astype("Int64")
    data = ensure_numeric(data, ["hc_pwt"])
    data.to_csv(INTERMEDIATE / "source_pwt_pilot.csv", index=False)
    return data


def load_barro_lee() -> pd.DataFrame:
    data = pd.read_csv(RAW / "barro_lee" / "BL2013_MF1599_v2.2.csv")
    data = data[data["WBcode"].isin(ISO3S)].copy()
    data = data[(data["sex"] == "MF") & (data["agefrom"] == 15) & (data["ageto"] == 999)]
    data = data[["WBcode", "year", "yr_sch"]].rename(columns={"WBcode": "iso3", "yr_sch": "school_years"})
    data["year"] = pd.to_numeric(data["year"], errors="coerce").astype("Int64")
    data = ensure_numeric(data, ["school_years"])
    data.to_csv(INTERMEDIATE / "source_barro_lee_pilot.csv", index=False)
    return data


def load_vdem() -> pd.DataFrame:
    path = INTERMEDIATE / "vdem" / "vdemdata-16" / "data" / "vdem.RData"
    vdem = rdata.read_rda(path)["vdem"]
    columns = ["country_text_id", "year", "v2x_polyarchy", "v2x_libdem", "v2x_rule", "v2x_corr", "v2xlg_legcon"]
    missing = [c for c in columns if c not in vdem.columns]
    if missing:
        raise RuntimeError(f"Missing V-Dem columns: {missing}")
    data = vdem[columns].copy()
    data = data[data["country_text_id"].isin(ISO3S)]
    data = data.rename(columns={
        "country_text_id": "iso3",
        "v2x_polyarchy": "vdem_polyarchy",
        "v2x_libdem": "vdem_libdem",
        "v2x_rule": "vdem_rulelaw",
        "v2x_corr": "vdem_corruption",
        "v2xlg_legcon": "vdem_legcon",
    })
    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data = data[data["year"].between(START_YEAR, END_YEAR)].copy()
    data["year"] = data["year"].astype(int)
    data = ensure_numeric(data, ["vdem_polyarchy", "vdem_libdem", "vdem_rulelaw", "vdem_corruption", "vdem_legcon"])
    data = data.drop_duplicates(["iso3", "year"]).sort_values(["iso3", "year"])
    data.to_csv(INTERMEDIATE / "source_vdem_pilot.csv", index=False)
    return data

def load_polity() -> pd.DataFrame:
    data = pd.read_excel(RAW / "polity5" / "p5v2018.xls", engine="calamine")
    data["polity2"] = clean_polity_values(data["polity2"])
    frames = []
    for iso3 in ISO3S:
        country = COUNTRY_BY_ISO[iso3]["polity"]
        if iso3 == "DEU":
            west = data[(data["country"] == "Germany West") & data["year"].between(START_YEAR, 1989)].copy()
            west["iso3"] = iso3
            west["polity_entity"] = "Germany West"
            frames.append(west)
            unified = data[(data["country"] == "Germany") & data["year"].between(1990, END_YEAR)].copy()
            unified["iso3"] = iso3
            unified["polity_entity"] = "Germany"
            frames.append(unified)
        else:
            frame = data[(data["country"] == country) & data["year"].between(START_YEAR, END_YEAR)].copy()
            frame["iso3"] = iso3
            frame["polity_entity"] = country
            frames.append(frame)
    result = pd.concat(frames, ignore_index=True)[["iso3", "year", "polity2", "polity_entity"]]
    result = result.drop_duplicates(["iso3", "year"], keep="first").sort_values(["iso3", "year"])
    result.to_csv(INTERMEDIATE / "source_polity5_pilot.csv", index=False)
    return result


def load_ucdp() -> pd.DataFrame:
    with zipfile.ZipFile(RAW / "ucdp" / "ucdp-prio-acd-261-csv.zip") as archive:
        acd = pd.read_csv(archive.open(archive.namelist()[0]))
    acd = acd[acd["year"].between(START_YEAR, END_YEAR)].copy()
    rows = []
    for iso3 in ISO3S:
        spec = COUNTRY_BY_ISO[iso3]
        subset = acd[(acd["year"] >= spec["ucdp_min_year"]) & (acd["location"].isin(spec["ucdp_locations"]))]
        for year in sorted(subset["year"].unique()):
            rows.append({
                "iso3": iso3,
                "year": int(year),
                "conflict_incidence": 1,
                "conflict_intensity": int(subset.loc[subset["year"] == year, "intensity_level"].max()),
            })
    incidence = pd.DataFrame(rows, columns=["iso3", "year", "conflict_incidence", "conflict_intensity"])

    coverage_rows = []
    for iso3 in ISO3S:
        min_year = max(START_YEAR, int(COUNTRY_BY_ISO[iso3]["ucdp_min_year"]))
        for year in range(min_year, END_YEAR + 1):
            coverage_rows.append({"iso3": iso3, "year": year})
    coverage_grid = pd.DataFrame(coverage_rows)

    with zipfile.ZipFile(RAW / "ucdp" / "ucdp-brd-conf-261-csv.zip") as archive:
        brd = pd.read_csv(archive.open(archive.namelist()[0]))
    brd = brd[brd["year"].between(START_YEAR, END_YEAR)].copy()
    death_rows = []
    for iso3 in ISO3S:
        spec = COUNTRY_BY_ISO[iso3]
        subset = brd[(brd["year"] >= spec["ucdp_min_year"]) & (brd["location_inc"].isin(spec["ucdp_locations"]))]
        if not subset.empty:
            grouped = subset.groupby("year", as_index=False)["bd_best"].sum()
            for _, row in grouped.iterrows():
                death_rows.append({"iso3": iso3, "year": int(row["year"]), "battle_deaths": float(row["bd_best"])})
    deaths = pd.DataFrame(death_rows, columns=["iso3", "year", "battle_deaths"])

    result = coverage_grid.merge(incidence, on=["iso3", "year"], how="left").merge(deaths, on=["iso3", "year"], how="left")
    result["conflict_incidence"] = result["conflict_incidence"].fillna(0)
    result["conflict_intensity"] = result["conflict_intensity"].fillna(0)
    result["battle_deaths"] = result["battle_deaths"].fillna(0)
    result.to_csv(INTERMEDIATE / "source_ucdp_pilot.csv", index=False)
    return result
def load_cepii() -> pd.DataFrame:
    geo = pd.read_excel(RAW / "cepii" / "geo_cepii.xls", engine="calamine")
    geo = geo[geo["iso3"].isin(ISO3S)].copy()
    geo = geo.sort_values(["iso3", "cap"]).drop_duplicates("iso3", keep="last")
    geo["abs_latitude"] = pd.to_numeric(geo["lat"], errors="coerce").abs()
    result = geo[["iso3", "area", "landlocked", "continent", "lat", "lon", "abs_latitude"]].copy()
    result = ensure_numeric(result, ["area", "landlocked", "lat", "lon", "abs_latitude"])
    result.to_csv(INTERMEDIATE / "source_cepii_pilot.csv", index=False)
    return result


def load_worldbank_meta() -> pd.DataFrame:
    payload = read_json(RAW / "worldbank_meta" / "countries.json")
    rows = payload[1]
    frame = pd.DataFrame([{
        "iso3": row.get("id"),
        "wb_country_name": row.get("name"),
        "region_wb": row.get("region", {}).get("value"),
        "income_group_wb": row.get("incomeLevel", {}).get("value"),
        "wb_capital": row.get("capitalCity"),
        "wb_longitude": row.get("longitude"),
        "wb_latitude": row.get("latitude"),
    } for row in rows])
    frame = frame[frame["iso3"].isin(ISO3S)].copy()
    frame.to_csv(INTERMEDIATE / "source_worldbank_meta_pilot.csv", index=False)
    return frame


def load_qog() -> pd.DataFrame:
    qog = pd.read_csv(RAW / "qog" / "qog_bas_ts_jan24.csv", usecols=["ccodealp", "ht_colonial", "ht_region"], low_memory=False)
    qog = qog[qog["ccodealp"].isin(ISO3S)].copy()
    result = qog.groupby("ccodealp", as_index=False).agg(
        qog_colonial_code=("ht_colonial", "first"),
        qog_region_code=("ht_region", "first"),
    )
    result = result.rename(columns={"ccodealp": "iso3"})
    result.to_csv(INTERMEDIATE / "source_qog_pilot.csv", index=False)
    return result


def build_crosswalk() -> pd.DataFrame:
    crosswalk = pd.DataFrame(PILOT_COUNTRIES)
    crosswalk = crosswalk.merge(load_worldbank_meta(), on="iso3", how="left")
    crosswalk = crosswalk.merge(load_cepii(), on="iso3", how="left")
    crosswalk = crosswalk.merge(load_qog(), on="iso3", how="left")
    crosswalk["sovereign"] = 1
    crosswalk["pilot_country"] = 1
    crosswalk.to_csv(INTERMEDIATE / "country_crosswalk.csv", index=False)
    return crosswalk