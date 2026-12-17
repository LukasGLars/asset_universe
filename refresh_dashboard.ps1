# Refreshes the LOCAL dashboard (comparison_results\dashboard_local.html) with today's
# series and the exact buy/sell amounts. Run it after the daily sync (it pulls that).
# Touches only gitignored files (price store, dashboard_local.html); safe on a clean tree.
$ROOT = "C:\Users\lukas.larsson\Desktop\asset_universe"
Set-Location $ROOT
$env:PYTHONIOENCODING = "utf-8"

"[1/3] pull synced series + portfolio.toml"
git pull --ff-only origin master

"[2/3] refresh local prices"
python -m asset_universe.update 2>&1 | Select-Object -Last 3

"[3/3] build dashboard_local.html"
python build_dashboard.py --local

"Open: $ROOT\comparison_results\dashboard_local.html"
