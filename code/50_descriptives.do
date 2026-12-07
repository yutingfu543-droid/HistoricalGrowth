version 17
clear all
set more off

global root "D:/CodexData/Projects/HistoricalGrowth"

use "$root/outputs/stata/analysis_country_year_labelled.dta", clear
summarize gdp_pc_growth gdp_growth pop_growth gfcf_pct_gdp trade_pct_gdp hc_pwt vdem_polyarchy vdem_rulelaw polity2 conflict_incidence battle_deaths_per_100k, detail
correlate gdp_pc_growth gfcf_pct_gdp trade_pct_gdp hc_pwt vdem_polyarchy polity2 conflict_incidence, pairwise

use "$root/outputs/stata/analysis_country_5year_labelled.dta", clear
summarize gdp_pc_growth gdp_growth gfcf_pct_gdp trade_pct_gdp hc_pwt vdem_polyarchy vdem_rulelaw polity2 conflict_incidence, detail
correlate gdp_pc_growth gfcf_pct_gdp trade_pct_gdp hc_pwt vdem_polyarchy polity2 conflict_incidence, pairwise