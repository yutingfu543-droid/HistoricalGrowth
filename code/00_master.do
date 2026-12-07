version 17
clear all
set more off

global root "D:/CodexData/Projects/HistoricalGrowth"
capture log close _all
log using "$root/logs/stata_master.log", replace text

do "$root/code/10_label_and_save.do"
do "$root/code/40_validate.do"
do "$root/code/50_descriptives.do"

log close