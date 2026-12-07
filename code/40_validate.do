version 17
clear all
set more off

global root "D:/CodexData/Projects/HistoricalGrowth"

import delimited using "$root/final/analysis_country_year.csv", clear varnames(1) case(preserve)
isid iso3 year
assert _N == 1110
assert inrange(year, 1950, 2023)
assert !missing(gdp_pc_primary)
assert !missing(vdem_polyarchy)
count if missing(conflict_incidence)
assert r(N) <= 60
count if !inrange(gdp_pc_growth, -50, 50) & !missing(gdp_pc_growth)
display as text "Annual observations outside [-50,50]: " as result r(N)

import delimited using "$root/final/analysis_country_5year.csv", clear varnames(1) case(preserve)
isid iso3 period5
assert _N == 225
assert !missing(gdp_pc_primary)
assert !missing(vdem_polyarchy)
count if missing(gdp_pc_growth)
display as text "Five-year observations with missing growth: " as result r(N)

display as text "All structural validation checks passed."