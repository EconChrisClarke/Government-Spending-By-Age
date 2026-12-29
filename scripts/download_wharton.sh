#!/bin/sh
# Penn Wharton's workbook is their copyrighted file, so it is downloaded rather than stored here.
mkdir -p "$(dirname "$0")/../data/raw/wharton"
curl -sSL -o "$(dirname "$0")/../data/raw/wharton/pwbm_fy2025_by_age.xlsx" \
  https://budgetmodel.wharton.upenn.edu/downloads/how-federal-spending-is-distributed-by-age-group-in-fy2025.xlsx
