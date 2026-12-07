from pathlib import Path

PROJECT_ROOT = Path(r"D:\CodexData\Projects\HistoricalGrowth")
RAW = PROJECT_ROOT / "raw"
INTERMEDIATE = PROJECT_ROOT / "intermediate"
FINAL = PROJECT_ROOT / "final"
DOCS = PROJECT_ROOT / "docs"
LOGS = PROJECT_ROOT / "logs"
OUTPUTS = PROJECT_ROOT / "outputs"

START_YEAR = 1950
END_YEAR = 2023

PILOT_COUNTRIES = [
    {"iso3": "USA", "country": "United States", "vdem": "USA", "polity": "United States", "ucdp_locations": ["United States of America"], "ucdp_min_year": 1950, "legal_origin": "English", "colonial_origin": "British colony; independence 1776"},
    {"iso3": "MEX", "country": "Mexico", "vdem": "MEX", "polity": "Mexico", "ucdp_locations": ["Mexico"], "ucdp_min_year": 1950, "legal_origin": "French", "colonial_origin": "Spanish colony; independence 1821"},
    {"iso3": "BRA", "country": "Brazil", "vdem": "BRA", "polity": "Brazil", "ucdp_locations": ["Brazil"], "ucdp_min_year": 1950, "legal_origin": "French", "colonial_origin": "Portuguese colony; independence 1822"},
    {"iso3": "ARG", "country": "Argentina", "vdem": "ARG", "polity": "Argentina", "ucdp_locations": ["Argentina", "Argentina, United Kingdom"], "ucdp_min_year": 1950, "legal_origin": "French", "colonial_origin": "Spanish colony; independence 1816"},
    {"iso3": "GBR", "country": "United Kingdom", "vdem": "GBR", "polity": "United Kingdom", "ucdp_locations": ["United Kingdom", "United Kingdom, United States of America, Yemen (North Yemen)"], "ucdp_min_year": 1950, "legal_origin": "English", "colonial_origin": "No modern colonial ruler"},
    {"iso3": "DEU", "country": "Germany", "vdem": "DEU", "polity": "Germany", "ucdp_locations": ["Germany", "Germany West", "Germany East"], "ucdp_min_year": 1950, "legal_origin": "German", "colonial_origin": "No modern colonial ruler"},
    {"iso3": "RUS", "country": "Russia", "vdem": "RUS", "polity": "Russia", "ucdp_locations": ["Russia (Soviet Union)"], "ucdp_min_year": 1991, "legal_origin": "Socialist", "colonial_origin": "No modern colonial ruler; Soviet successor state"},
    {"iso3": "TUR", "country": "Turkiye", "vdem": "TUR", "polity": "Turkey", "ucdp_locations": ["Turkey", "Cyprus, Turkey"], "ucdp_min_year": 1950, "legal_origin": "French", "colonial_origin": "Ottoman successor state; republic 1923"},
    {"iso3": "CHN", "country": "China", "vdem": "CHN", "polity": "China", "ucdp_locations": ["China", "China, India", "China, Myanmar (Burma)", "China, Russia (Soviet Union)", "China, Taiwan", "China, Vietnam (North Vietnam)"], "ucdp_min_year": 1950, "legal_origin": "Socialist", "colonial_origin": "No modern colonial ruler; semicolonial treaty ports before 1949"},
    {"iso3": "JPN", "country": "Japan", "vdem": "JPN", "polity": "Japan", "ucdp_locations": ["Japan"], "ucdp_min_year": 1950, "legal_origin": "German", "colonial_origin": "No modern colonial ruler"},
    {"iso3": "KOR", "country": "Korea, Rep.", "vdem": "KOR", "polity": "Korea South", "ucdp_locations": ["North Korea, South Korea"], "ucdp_min_year": 1950, "legal_origin": "German", "colonial_origin": "Japanese colony 1910-1945; republic 1948"},
    {"iso3": "IND", "country": "India", "vdem": "IND", "polity": "India", "ucdp_locations": ["India", "China, India", "Hyderabad, India", "India, Pakistan"], "ucdp_min_year": 1950, "legal_origin": "English", "colonial_origin": "British colony; independence 1947"},
    {"iso3": "IDN", "country": "Indonesia", "vdem": "IDN", "polity": "Indonesia", "ucdp_locations": ["Indonesia", "Indonesia, Malaysia", "Indonesia, Netherlands"], "ucdp_min_year": 1950, "legal_origin": "French", "colonial_origin": "Dutch colony; independence 1945/1949"},
    {"iso3": "NGA", "country": "Nigeria", "vdem": "NGA", "polity": "Nigeria", "ucdp_locations": ["Nigeria", "Cameroon, Nigeria", "Chad, Nigeria"], "ucdp_min_year": 1960, "legal_origin": "English", "colonial_origin": "British colony; independence 1960"},
    {"iso3": "ZAF", "country": "South Africa", "vdem": "ZAF", "polity": "South Africa", "ucdp_locations": ["South Africa"], "ucdp_min_year": 1950, "legal_origin": "English", "colonial_origin": "British and Dutch colonial settlement; union 1910"},
]

WDI_INDICATORS = {
    "NY.GDP.PCAP.KD": "gdp_pc_wdi",
    "NY.GDP.MKTP.KD": "gdp_wdi",
    "SP.POP.TOTL": "pop",
    "SP.POP.GROW": "pop_growth_wdi",
    "NE.GDI.TOTL.ZS": "gfcf_pct_gdp",
    "NE.CON.GOVT.ZS": "gov_cons_pct_gdp",
    "NE.TRD.GNFS.ZS": "trade_pct_gdp",
    "BX.KLT.DINV.WD.GD.ZS": "fdi_pct_gdp",
    "FP.CPI.TOTL.ZG": "inflation_pct",
    "NY.GDP.TOTL.RT.ZS": "resource_rents_pct_gdp",
    "NV.AGR.TOTL.ZS": "agri_pct_gdp",
    "NV.IND.TOTL.ZS": "industry_pct_gdp",
    "NV.SRV.TOTL.ZS": "services_pct_gdp",
    "SP.URB.TOTL.IN.ZS": "urban_pct",
    "FS.AST.PRVT.GD.ZS": "credit_priv_pct_gdp",
    "SE.XPD.TOTL.GD.ZS": "edu_exp_pct_gdp",
    "SE.PRM.ENRR": "enroll_primary",
    "SE.SEC.ENRR": "enroll_secondary",
    "SE.TER.ENRR": "enroll_tertiary",
    "GB.XPD.RSDV.GD.ZS": "rd_exp_pct_gdp",
}