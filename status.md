==============================================================
ASSET UNIVERSE -- REACTOR CORE C -- PORTFOLIO SNAPSHOT
==============================================================================
Position                Shares      Price    Value SEK     Wt    Tgt   Drift
------------------------------------------------------------------------------
  Gold                     141     758 kr   106,846 kr   9.4%  10.0%   -0.6%
  Silver                     -     424 kr         0 kr   0.0%   0.0%   +0.0%
  Eli Lilly                 19  14,564 kr   276,718 kr  24.5%  25.0%   -0.5%
  Walmart                    -   1,306 kr         0 kr   0.0%   0.0%   +0.0%
  Cameco                     -     682 kr         0 kr   0.0%   0.0%   +0.0%
  Vertiv                     -   1,914 kr         0 kr   0.0%   0.0%   +0.0%
  Broadcom                  66   3,273 kr   216,031 kr  19.1%  20.0%   -0.9%
  Visa                      13   4,549 kr    59,142 kr   5.2%  10.0%   -4.8%
  Howmet Aerospace           -   2,412 kr         0 kr   0.0%   0.0%   +0.0%
  Spiltan Räntefond     738.53     153 kr   113,143 kr  10.0%   0.0%  +10.0%
  War Chest                  -     manual        19 kr   0.0%   0.0%   +0.0%
  Reactor Core Cash          -     manual   102,948 kr   9.1%  10.0%   -0.9%
  Virtune Bitcoin            -      82 kr         0 kr   0.0%   0.0%   +0.0%
  Virtune Staked ETH         -      36 kr         0 kr   0.0%   0.0%   +0.0%
  LF Global Index       419.65     612 kr   256,708 kr  22.7%  25.0%   -2.3%
------------------------------------------------------------------------------
  TPV                                        1,131,554 kr
    Reactor Core            761,685 kr  (67.3%)   target 65.0%  drift +2.3%
    Global Index            256,708 kr  (22.7%)   target 25.0%  drift -2.3%
    Home Base               113,143 kr  (10.0%)   target 10.0%  drift -0.0%
    Crypto Sleeve                 0 kr  ( 0.0%)   target  0.0%  drift +0.0%
    War Chest                    19 kr  ( 0.0%)   target  0.0%  drift +0.0%

==============================================================
FI@50 PACE TRACKER
==============================================================
  Start  (2025-07-21)  :       925,983 kr
  Now                     :     1,131,554 kr
  Threshold (2026 kr)     :    16,150,000 kr   (indexed 2.0%/yr)
  Trigger now             :    16,453,140 kr
  Trigger @ horizon       :    20,798,454 kr
  Years remaining         :  11.8

  AWAR (trailing)         :  +15.5%
  Required CAGR           :  +25.4%
  Status                  :  BEHIND  (-9.8% margin)

  Projected @ AWAR        :     8,522,118 kr
  vs target               :   -12,276,336 kr  (deficit)

  Scenario         CAGR       Projected     FI date   (incl. 6,000 kr/mo contributions)
  ------------------------------------------------------------------------
  Bear           +10%       5,080,552 kr       ~2056
  Conservative   +15%       8,106,932 kr       ~2046
  Base           +20%      12,834,630 kr       ~2042
  Current AWAR   +16%       8,522,118 kr       ~2046
  Bull           +30%      31,157,888 kr       ~2037

==============================================================
MACRO REGIME
==============================================================

  Feature                 Value   Regime  
  ------------------------------------------
  Nominal 10Y             5.01%   HIGH
  Real Yield             +2.88%   HIGH  ^
  Breakeven               2.11%   MID
  HY OAS                360 bps   WIDE
  IG Credit               1.55%   TIGHT
  Curve 10Y-3M          +54 bps   LOW
  Curve 10Y-2Y          +14 bps   LOW
  SE 10Y                   nan%   --
  USD                     124.6   STRONG

  HY 20d delta  : +26 bps  (widening)
  Confidence    : HIGH
  Data through  : 2026-12-09

==============================================================
PORTFOLIO SIGNALS
==============================================================

  Base: ry=HIGH  nominal_10y=HIGH  baa10y=TIGHT  usd=STRONG

  Position          Wt    21d   63d   63d med  252d med  W252     N  Note
  ----------------------------------------------------------------------
  Gold            9.4%     --    --     +2.3%     +4.0%   85%   607  no mom data
  Silver          0.0%     --    --     +2.6%     +4.4%   75%   606  no mom data
  Eli Lilly      24.5%    MID  HIGH     -0.7%     -0.7%   40%    84  
  Walmart         0.0%    MID  HIGH     +0.6%     +0.6%   66%    93  
  Cameco          0.0%    LOW   LOW     +1.7%     +1.7%   63%   139  
  Vertiv          0.0%    LOW   LOW     -1.2%     -1.2%   45%   143  
  Broadcom       19.1%    LOW   LOW     +2.1%     +2.1%   69%   143  

==============================================================
TACTICAL RULES
==============================================================

  Silver GSR Tactical
    GSR now        : 83.62  (as of 2026-12-09)
    60d GSR peak   : 87.24
    Fall from peak : 4.2%  (no (need >=5% fall for signal))
    T1 threshold   : 83.36  |  T2: 86.45  |  Exit: 62.56
    Signal         : INACTIVE
    Action         : No action -- hold base

  AVGO Trend Diagnostic  [guard RETIRED as a rotation rule -- PR #88]
    AVGO now       : $316.37  (as of 2026-12-09)
    200d SMA       : $366.66  (-13.7% gap)
    5d ROC         : -7.0%  (gap-down buy level: -10%)
    Signal         : DEFENSIVE  (trigger: MA)  -- informational, no rotation
    LLY stress     : inactive  ($1407.69 vs 200d SMA $1139.46, 5d ROC -0.2%)
    Joint stress   : inactive  -- retired alongside the guard, shown for continuity only
    Action         : No action -- guard retired as a rotation rule (see PR #88); reading is diagnostic only

  AVGO Volatility-Targeted Weight  [RETIRED 2026-08-18 -- diagnostic only]
    Trailing 21d vol : 73.2% (annualized)
    Long-run avg vol : 35.6% (annualized)
    Scalar           : 0.49x  (clipped to [0.30x, 1.30x])
    Would-be weights : Gold 33.6%  AVGO 19.5%  LLY 47.0%
    NOT ACTED ON     : routing + rebalance use the static base (see MEMORY.md)

  AVGO Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $3.91 vs $3.83  (+2.1% surprise)
    TTM EPS (non-GAAP actual)  : $11.72
    Forward EPS (+1yr est.)    : $30.36
    Fwd/Trail ratio (normalized): 2.59x  (mid-pack vs. real AI/semi peers; corrected 2026-07-06 from a GAAP/non-GAAP mismatched 3.22x)
    Revenue (latest qtr, actual): $29.59B  (TTM YoY: +48.7%)
    Next-qtr revenue consensus : $38.80B (implied YoY +100.9%)
    Next earnings  : 2026-12-09
    Reminder       : not_due
    Latest quarter : 2026-10-31
    Beat streak    : 4
    Guidance trend : flat  (+1yr estimate vs. 90 days ago)

  LLY Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $7.48 vs $6.35  (+17.9% surprise)
    TTM EPS (non-GAAP actual)  : $31.95
    Forward EPS (+1yr est.)    : $50.95
    Fwd/Trail ratio (normalized): 1.59x  (baseline established 2026-07-06)
    Revenue (latest qtr, actual): $24.40B  (TTM YoY: +45.5%)
    Next-qtr revenue consensus : $24.76B (implied YoY +28.3%)
    Next earnings  : 2027-02-03
    Reminder       : not_due
    Latest quarter : 2026-09-30
    Beat streak    : 4
    Guidance trend : revising up  (+1yr estimate vs. 90 days ago)

  Sightline  [hold-or-cut only -- never resizes]
    AVGO (Broadcom)
      Observable : AI semiconductor revenue, as stated by management each quarter
      Latest     : FY26Q3: 16.7 (+221% YoY)
      State      : HOLD
      Eroding    : YoY < 0 in any quarter, OR next quarter GUIDED below the same quarter a year earlier (forward rule, 2026-11-04)
      Action     : CUT: sell the full position
      Auto-read  : parse_failed 8-K 2026-12-09 -- record manually
    LLY (Eli Lilly)
      Observable : Mounjaro + Zepbound combined worldwide revenue
      Latest     : 2026Q3: 16 (+58% YoY)
      State      : HOLD
      Eroding    : YoY < 0 in any quarter, OR a NEW FDA boxed warning (beyond the thyroid C-cell warning on the label since 2022) / market withdrawal for tirzepatide (permanent, no constructive path)
      Action     : CUT: sell the full position
      Auto-read  : recorded 2026Q3 (8-K 2026-10-29)
    V (Visa)
      Observable : Payments volume growth, constant dollars, as stated in each quarterly release
      Latest     : 2026Q3: +9% YoY | net revenue: 2026Q3: +13% YoY
      State      : HOLD
      Eroding    : YoY < 0 in any quarter (the release states the growth rate; a decline means card spending itself is shrinking)
      Also       : Net revenue growth, as stated in each quarterly release -- YoY < 0 in any quarter (fee-model break: spending can grow while Visa earns less per transaction -- the regulatory risk)
      Action     : CUT: sell the full position
      Auto-read  : already_recorded 2026Q3 (8-K 2026-10-27)
    gold: EXEMPT -- Strategic anchor, held for a portfolio-level reason. No disclosed observable exists. Exit only on a mission change, which is outside Sightline's scope by construction.
    crypto_sleeve: EXEMPT -- Mechanical sleeve (BTC + staked ETH ETPs): hold-or-cut is delegated to its own MA50/100/200 ensemble rule and the 3-losing-cycles kill switch. No disclosed observable exists.
    global_index: EXEMPT -- Broad market index fund: no single thesis to break. Held for diversification; governed by its target and the rebalance band only.

  Opportunistic Sleeve
    Status         : CLOSED (0/1 position)
    Best candidate : CVNA (Carvana Co.)  $75.94  (ext +13.4%, 21d med +2.7%, ave +5.5%, win 55.8%, div THIN, drift -0.0%)
    Plan           : buy near $75.94, hold ~21d, stop = MA50-5% then trails 3% once +5% gain
    Open           : run_entry_screen.py --open CVNA <fill_price> <shares> <capital_sek>
    VIX review     : 20.73  (65% percentile, spiking) -- for review, not a gate
    Basket-crash   : none eligible today

  Crypto Trend Sleeve
    Status         : inactive -- no crypto leg carries a target (no alerts)

==============================================================
NEXT CONTRIBUTION
==============================================================

  Next kr        -> Visa
    Current wt (of Reactor Core) : 5.8%
    Target wt (config)           : 10.0%
    Gap                          : +4.2%
    Gate                         : OPEN
    Note: not funded by contributions -- 
    Denominator: 1,018,392 kr (6 positions carrying a target)

  Recession Mode  [Growth-Trend: S&P < 10m avg AND unemployment > 12m avg, month-end; ON shifts 20% LF Global Index -> cash]
    Recession mode status: OFF  (2026-11: S&P 733 vs 10m avg 731 [above]; unemployment 4.1% vs 12m avg 4.27% [not rising])
    Action: OFF -- targets normal (LF Global Index 25%, cash 10%); LF Global Index is ~0 kr below its target.

  Rebalance Check  [existing capital, band: 10pp absolute gap to target]
    Broadcom status: HOLD  (21.2% actual vs 20.0% target, gap -1.2%)
    Eli Lilly status: HOLD  (27.2% actual vs 25.0% target, gap -2.2%)
    Gold status: HOLD  (10.5% actual vs 10.0% target, gap -0.5%)
    LF Global Index status: HOLD  (25.2% actual vs 25.0% target, gap -0.2%)
    Reactor Core Cash status: HOLD  (10.1% actual vs 10.0% target, gap -0.1%)
    Visa status: HOLD  (5.8% actual vs 10.0% target, gap +4.2%)

  Reactor Core Cash
    Balance        : 102,948 kr  (10.1% vs 10% target)
    Above target   : 1,109 kr
    Action         : deploy -> Visa

  Crash Plan  [cash 102,948 kr; 3 tranches of 33,946 kr bought in halves, max 2 per holding; trigger 5d <= -10%; caps Broadcom 25%, Eli Lilly 28%, LF Global Index 38%]
    Broadcom status: PAUSED  (5d -7.0%; no crash buys -- operator pause; resume: python crash_plan.py resume "Broadcom")
    Eli Lilly status: ARMED  (5d -0.2%, trigger -10%)
    LF Global Index status: ARMED  (5d -1.0%, trigger -10%)

  Market Watch  [early warnings -- awareness only, no trade; crash plan, band and recession mode act]
    Trend break status: ON  (S&P 725 vs 200d avg 734 (-1.3%); ON = 3 closes in a row below; risk of a 10% drawdown ~4x normal in that state)
    Labour cracking status: OFF  (real-time Sahm -0.03 (>= 0.50); claims 4wk avg 193k, +0% vs 52w low (>= +20%); the path to deep, recession-type falls)
    Curve inverted status: OFF  (10y-3m 5d avg +0.65pp (ON < 0); classic late-cycle warning)
    Volatility stress status: OFF  (VIX 20.7 vs VIX3M 22.1 (ON = above for 3 closes); panic-level stress)
    Oil shock status: OFF  (WTI 1m avg $84, +42% y/y (ON >= +50%); ~2x the base odds of a 15% fall)

  Live Tracking  [Reactor Core C model vs LF Global Index, since 2026-12-01 close]
    Reactor Core C : -0.1%  (max drawdown -1.5%, rebalances 0)
    LF Global Index: -1.0%  (max drawdown -2.3%)
    Difference     : +0.9% pp  (ahead; through 2026-12-10)
    Your account   : -0.2%  (time-weighted, deposits removed; net deposits -435 kr; dividends count as deposits)
    Last bars      : Broadcom 2026-12-09, Eli Lilly 2026-12-09, Gold 2026-12-10, LF Global Index 2026-12-08, Visa 2026-12-09
    Note           : model at target weights (no contributions, cash 0%); not the account balance

==============================================================
  Regime check (2026-12-09): RY=HIGH  BAA=TIGHT  -- no confirmed flip (window=3d)
Building regime labels ...
  Conditions    : {'ry_regime': 'HIGH', 'baa10y_regime': 'TIGHT'}
  Matched dates : 1426  (2004-05-07 - 2026-12-09)  MODERATE

Computing capped 252d distributions for 51 candidates ...
  SNDK      hist=2yr  (below min 10yr, skipped)
  PLTR      hist=6yr  (below min 10yr, skipped)
  LITE      N= 613  mu= +20.9%  sigma= 58.8%  hist=11yr  [SINGLE]
  HOOD      hist=5yr  (below min 10yr, skipped)
  APP       hist=6yr  (below min 10yr, skipped)
  GEV       hist=3yr  (below min 10yr, skipped)
  CVNA      hist=10yr  (below min 10yr, skipped)
  HWM       N= 613  mu= +10.3%  sigma= 14.2%  hist=10yr  [SINGLE]
  VRT       hist=8yr  (below min 10yr, skipped)
  AVGO      N= 613  mu=  +5.4%  sigma= 24.2%  hist=17yr  [SINGLE]
  TRGP      N= 613  mu=  +3.8%  sigma= 15.6%  hist=16yr  [SINGLE]
  DELL      N= 613  mu=  -8.1%  sigma= 20.9%  hist=10yr  [SINGLE]
  IBKR      N= 719  mu=  -3.2%  sigma= 14.5%  hist=20yr  [THIN]
  STLD      N=1218  mu= +14.2%  sigma= 31.6%  hist=27yr  [MODERATE]
  PWR       N=1218  mu= +16.0%  sigma= 30.0%  hist=27yr  [MODERATE]
  VST       N= 613  mu=  -0.8%  sigma= 22.5%  hist=10yr  [SINGLE]
  NRG       N=1218  mu= +16.1%  sigma= 27.2%  hist=23yr  [MODERATE]
  ANET      N= 613  mu=  +4.3%  sigma= 28.4%  hist=12yr  [SINGLE]
  CF        excluded (see EXCLUDE_TICKERS)
  DECK      N=1218  mu= +31.1%  sigma= 55.0%  hist=27yr  [MODERATE]
  BKNG      N=1218  mu= +31.7%  sigma= 50.6%  hist=27yr  [MODERATE]
  WDC       N=1218  mu=  +7.8%  sigma= 32.6%  hist=27yr  [MODERATE]
  CIEN      N=1218  mu= +11.9%  sigma= 26.3%  hist=27yr  [MODERATE]
  EXV1.DE   no data
  CMI       N=1218  mu= +23.0%  sigma= 33.6%  hist=27yr  [MODERATE]
  GM        N= 613  mu=  +1.3%  sigma= 14.3%  hist=16yr  [SINGLE]
  COHR      max_up=71%  (M&A / corporate event detected, skipped)
  FTNT      N= 613  mu=  -7.5%  sigma= 10.2%  hist=17yr  [SINGLE]
  GS        N=1218  mu=  +7.5%  sigma= 24.8%  hist=27yr  [MODERATE]
  CFG       N= 613  mu=  +7.3%  sigma= 19.1%  hist=12yr  [SINGLE]
  TPR       N=1218  mu= +12.1%  sigma= 25.0%  hist=26yr  [MODERATE]
  PHAG.L    no data
  NVDA      N=1218  mu= +18.9%  sigma= 35.6%  hist=27yr  [MODERATE]
  SSAB-B.ST  no data
  RL        N=1218  mu= +10.4%  sigma= 26.5%  hist=27yr  [MODERATE]
  ABB.ST    no data
  FOXA      hist=8yr  (below min 10yr, skipped)
  CEG       hist=5yr  (below min 10yr, skipped)
  GRMN      N=1218  mu= +28.9%  sigma= 34.4%  hist=26yr  [MODERATE]
  FIX       N=1218  mu= +10.0%  sigma= 22.6%  hist=27yr  [MODERATE]
  FOX       hist=8yr  (below min 10yr, skipped)
  FCX       N=1218  mu= +12.4%  sigma= 26.3%  hist=27yr  [MODERATE]
  APH       N=1218  mu=  +9.4%  sigma= 19.9%  hist=27yr  [MODERATE]
  MPWR      N=1213  mu= +14.2%  sigma= 34.2%  hist=22yr  [MODERATE]
  TEL2-B.ST  no data
  EME       N=1218  mu= +10.8%  sigma= 26.8%  hist=27yr  [MODERATE]
  SI_F      N=1218  mu=  +8.8%  sigma= 20.0%  hist=26yr  [MODERATE]
  PM        N= 613  mu=  +8.9%  sigma= 12.1%  hist=19yr  [SINGLE]
  4GLD.DE   no data
  PPFB.DE   no data
  GC_F      N=1218  mu=  +7.8%  sigma=  8.0%  hist=26yr  [MODERATE]

Cross-sectional prior mu : +10.8%  (shrinkage target)
Shrinkage lambda         : 100  (asset needs N>>100 to be fully trusted)

Optimizing (50 restarts, 32 candidates) ...

========================================================================
PORTFOLIO OPTIMIZER  --  Regime: RY=HIGH + BAA10Y=TIGHT
========================================================================
  Universe       : top 50 screen candidates + GC_F
  Matched dates  : 1426  MODERATE
  Shrinkage      : lambda=100  prior=+10.8%

  Ticker     Weight   mu(raw)   mu(shr)    sigma      N   Hist       Div
  -----------------------------------------------------------------
  GRMN        35.0%    +28.9%    +27.6%    34.4%   1218    26yr  MODERATE
  BKNG        32.3%    +31.7%    +30.1%    50.6%   1218    27yr  MODERATE
  DECK        25.7%    +31.1%    +29.6%    55.0%   1218    27yr  MODERATE
  GC_F         5.0%     +7.8%     +8.0%     8.0%   1218    26yr  MODERATE  [gold]
  CMI          2.0%    +23.0%    +22.0%    33.6%   1218    27yr  MODERATE

  Active positions   : 5  (weight >= 1%)
  Equal-weight g(w)  : +11.5%  (benchmark)
  Optimized g(w)     : +24.7%

  WARNING: only 5 active positions — below recommended minimum of 6.
  Consider reducing MAX_W or increasing N_CANDIDATES.

  NOTE: g(w) is an approximation. mu/sigma are regime-conditional,
  capped at regime end. Shrinkage applied for short-history assets.
========================================================================
AVGO peer valuation snapshot -- 2026-12-10

Ticker        Price   TTM EPS   Fwd EPS  Fwd/Trail  Impl.growth   Fwd P/E   PEG(1y)
-----------------------------------------------------------------------------------
MU          $739.08    $75.51   $204.56      2.71x        +171%     3.61x      0.02
AMD         $437.85     $6.65    $17.63      2.65x        +165%    24.84x      0.15
AVGO*       $316.37    $11.72    $30.36      2.59x        +159%    10.42x      0.07
MRVL        $153.88     $4.07     $8.66      2.13x        +113%    17.76x      0.16
NVDA        $132.82     $8.39    $16.65      1.99x         +99%     7.98x      0.08
ASML      $1,309.24    $33.89    $56.98      1.68x         +68%    22.98x      0.34
ANET        $195.00     $3.91     $6.04      1.54x         +54%    32.30x      0.59
TSM         $341.43    $15.54    $23.42      1.51x         +51%    14.58x      0.29
QCOM        $160.97    $10.53    $12.14      1.15x         +15%    13.26x      0.87

* = AVGO

AVGO rank -- growth ratio (highest first): 3 of 9
AVGO rank -- forward P/E (cheapest first): 3 of 9
AVGO rank -- PEG(1y) (cheapest first)    : 2 of 9

Note: PEG(1y) is built on a 1-year forward growth estimate, not the conventional 5-year estimate PEG ratios (including yfinance's own pegRatio field, deliberately not fetched here) normally use. MEMORY.md's 2026-07-06 entry recorded AVGO's PEG as 0.41 alongside a 19.4x forward P/E -- those two never reconciled on the same basis (19.4 / 139% implied growth = 0.14, not 0.41). PEG(1y) above is internally consistent but not comparable to that historical figure or to any 5-year PEG from elsewhere.

AVGO and peers vs their OWN stored history (low percentile = cheap for that name)
Ticker     Fwd P/E   pctile   obs
AMD         24.84x       --    44
ANET        32.30x       --    44
ASML        22.98x       --    44
AVGO        10.42x       --    44
MRVL        17.76x       --    44
MU           3.61x       --    44
NVDA         7.98x       --    44
QCOM        13.26x       --    44
TSM         14.58x       --    44
  accruing -- 44/60 observations needed before a percentile is shown. Started 2026-10-18; cannot be backfilled.
