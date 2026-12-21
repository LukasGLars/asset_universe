==============================================================
ASSET UNIVERSE -- REACTOR CORE C -- PORTFOLIO SNAPSHOT
==============================================================================
Position                Shares      Price    Value SEK     Wt    Tgt   Drift
------------------------------------------------------------------------------
  Gold                     174     743 kr   129,235 kr  12.1%  10.0%   +2.1%
  Silver                     -     408 kr         0 kr   0.0%   0.0%   +0.0%
  Eli Lilly                 19  13,860 kr   263,339 kr  24.6%  25.0%   -0.4%
  Walmart                    -   1,284 kr         0 kr   0.0%   0.0%   +0.0%
  Cameco                     -     715 kr         0 kr   0.0%   0.0%   +0.0%
  Vertiv                     -   2,022 kr         0 kr   0.0%   0.0%   +0.0%
  Broadcom                  66   4,122 kr   272,027 kr  25.4%  20.0%   +5.4%
  Visa                      13   4,513 kr    58,673 kr   5.5%  10.0%   -4.5%
  Howmet Aerospace           -   2,534 kr         0 kr   0.0%   0.0%   +0.0%
  Spiltan Räntefond     738.53     153 kr   113,246 kr  10.6%   0.0%  +10.6%
  War Chest                  -     manual        19 kr   0.0%   0.0%   +0.0%
  Reactor Core Cash          -     manual   235,851 kr  22.0%  10.0%  +12.0%
  Virtune Bitcoin            -      78 kr         0 kr   0.0%   0.0%   +0.0%
  Virtune Staked ETH         -      37 kr         0 kr   0.0%   0.0%   +0.0%
  LF Global Index            -     623 kr         0 kr   0.0%  25.0%  -25.0%
------------------------------------------------------------------------------
  TPV                                        1,072,391 kr
    Reactor Core            959,126 kr  (89.4%)   target 65.0%  drift +24.4%
    Global Index                  0 kr  ( 0.0%)   target 25.0%  drift -25.0%
    Home Base               113,246 kr  (10.6%)   target 10.0%  drift +0.6%
    Crypto Sleeve                 0 kr  ( 0.0%)   target  0.0%  drift +0.0%
    War Chest                    19 kr  ( 0.0%)   target  0.0%  drift +0.0%

==============================================================
FI@50 PACE TRACKER
==============================================================
  Start  (2025-07-21)  :       925,983 kr
  Now                     :     1,072,391 kr
  Threshold (2026 kr)     :    16,150,000 kr   (indexed 2.0%/yr)
  Trigger now             :    16,462,956 kr
  Trigger @ horizon       :    20,798,454 kr
  Years remaining         :  11.8

  AWAR (trailing)         :  +10.9%
  Required CAGR           :  +25.9%
  Status                  :  BEHIND  (-15.0% margin)

  Projected @ AWAR        :     5,311,205 kr
  vs target               :   -15,487,249 kr  (deficit)

  Scenario         CAGR       Projected     FI date   (incl. 6,000 kr/mo contributions)
  ------------------------------------------------------------------------
  Bear           +10%       4,881,559 kr       ~2056
  Conservative   +15%       7,762,684 kr       ~2047
  Base           +20%      12,253,109 kr       ~2042
  Current AWAR   +11%       5,311,205 kr       ~2054
  Bull           +30%      29,600,906 kr       ~2037

==============================================================
MACRO REGIME
==============================================================

  Feature                 Value   Regime  
  ------------------------------------------
  Nominal 10Y             4.99%   HIGH
  Real Yield             +2.86%   HIGH  ^
  Breakeven               2.14%   MID
  HY OAS                371 bps   WIDE
  IG Credit               1.59%   TIGHT
  Curve 10Y-3M          +56 bps   LOW
  Curve 10Y-2Y          +17 bps   LOW
  SE 10Y                  3.03%   MID
  USD                     125.2   STRONG

  HY 20d delta  : +19 bps  (widening)
  Confidence    : HIGH
  Data through  : 2026-12-18

==============================================================
PORTFOLIO SIGNALS
==============================================================

  Base: ry=HIGH  nominal_10y=HIGH  baa10y=TIGHT  usd=STRONG

  Position          Wt    21d   63d   63d med  252d med  W252     N  Note
  ----------------------------------------------------------------------
  Gold           12.1%    MID   LOW     +0.0%     +0.0%   51%    53  
  Silver          0.0%    LOW   LOW     +0.7%     +0.7%   61%    72  
  Eli Lilly      24.6%    LOW  HIGH     +2.4%     +2.4%   76%    62  
  Walmart         0.0%    LOW  HIGH     +1.1%     +1.1%   76%    46  
  Cameco          0.0%   HIGH   LOW     -2.1%     +0.1%   50%   614  ~base fallback
  Vertiv          0.0%    LOW   LOW     -0.9%     -0.9%   48%   157  
  Broadcom       25.4%   HIGH   MID     +3.2%     +6.0%   67%   614  ~base fallback

==============================================================
TACTICAL RULES
==============================================================

  Silver GSR Tactical
    GSR now        : 85.26  (as of 2026-12-18)
    60d GSR peak   : 87.61
    Fall from peak : 2.7%  (no (need >=5% fall for signal))
    T1 threshold   : 83.36  |  T2: 86.45  |  Exit: 62.56
    Signal         : INACTIVE
    Action         : No action -- hold base

  AVGO Trend Diagnostic  [guard RETIRED as a rotation rule -- PR #88]
    AVGO now       : $391.05  (as of 2026-12-18)
    200d SMA       : $367.98  (+6.3% gap)
    5d ROC         : +11.5%  (gap-down buy level: -10%)
    Signal         : BASE  (trigger: none)  -- informational, no rotation
    LLY stress     : inactive  ($1315.00 vs 200d SMA $1151.08, 5d ROC -4.4%)
    Joint stress   : inactive  -- retired alongside the guard, shown for continuity only
    Action         : No action -- guard retired as a rotation rule (see PR #88); reading is diagnostic only

  AVGO Volatility-Targeted Weight  [RETIRED 2026-08-18 -- diagnostic only]
    Trailing 21d vol : 75.4% (annualized)
    Long-run avg vol : 35.6% (annualized)
    Scalar           : 0.47x  (clipped to [0.30x, 1.30x])
    Would-be weights : Gold 33.8%  AVGO 18.9%  LLY 47.3%
    NOT ACTED ON     : routing + rebalance use the static base (see MEMORY.md)

  AVGO Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $3.91 vs $3.83  (+2.1% surprise)
    TTM EPS (non-GAAP actual)  : $13.14
    Forward EPS (+1yr est.)    : $30.69
    Fwd/Trail ratio (normalized): 2.34x  (mid-pack vs. real AI/semi peers; corrected 2026-07-06 from a GAAP/non-GAAP mismatched 3.22x)
    Revenue (latest qtr, actual): $35.44B  (TTM YoY: +66.7%)
    Next-qtr revenue consensus : $38.80B (implied YoY +100.9%)
    Next earnings  : 2027-03-03
    Reminder       : not_due
    Latest quarter : 2026-10-31
    Beat streak    : 5
    Guidance trend : revising up  (+1yr estimate vs. 90 days ago)

  LLY Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $7.48 vs $6.35  (+17.9% surprise)
    TTM EPS (non-GAAP actual)  : $31.95
    Forward EPS (+1yr est.)    : $51.11
    Fwd/Trail ratio (normalized): 1.60x  (baseline established 2026-07-06)
    Revenue (latest qtr, actual): $24.40B  (TTM YoY: +45.5%)
    Next-qtr revenue consensus : $24.77B (implied YoY +28.4%)
    Next earnings  : 2027-02-03
    Reminder       : not_due
    Latest quarter : 2026-09-30
    Beat streak    : 4
    Guidance trend : revising up  (+1yr estimate vs. 90 days ago)

  Sightline  [hold-or-cut only -- never resizes]
    AVGO (Broadcom)
      Observable : AI semiconductor revenue, as stated by management each quarter
      Latest     : FY26Q4: 22.3 (+243% YoY)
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
    SAAB (Saab)
      Observable : Order backlog at quarter end (SEK bn), as reported in each interim report
      Latest     : 2026Q3: 364.2 (+80% YoY)
      State      : HOLD
      Eroding    : YoY < 0 in any quarter (rearmament demand for Saab itself is shrinking, not just the war trade)
      Action     : CUT: sell the full position
      Reading    : OK -- up to date through 2026Q3; next 2026Q4 report expected by 2027-02-14
    gold: EXEMPT -- Strategic anchor, held for a portfolio-level reason. No disclosed observable exists. Exit only on a mission change, which is outside Sightline's scope by construction.
    crypto_sleeve: EXEMPT -- Mechanical sleeve (BTC + staked ETH ETPs): hold-or-cut is delegated to its own MA50/100/200 ensemble rule and the 3-losing-cycles kill switch. No disclosed observable exists.
    global_index: EXEMPT -- Broad market index fund: no single thesis to break. Held for diversification; governed by its target and the rebalance band only.

  Opportunistic Sleeve
    Status         : CLOSED (0/1 position)
    Best candidate : TRGP (Targa Resources Corp.)  $305.66  (ext +4.0%, 21d med +2.0%, ave +2.4%, win 65.3%, div THIN, drift -0.0%)
    Plan           : buy near $305.66, hold ~21d, stop = MA50-5% then trails 3% once +5% gain
    Open           : run_entry_screen.py --open TRGP <fill_price> <shares> <capital_sek>
    VIX review     : 17.39  (48% percentile, falling) -- for review, not a gate
    Basket-crash   : none eligible today

  Crypto Trend Sleeve
    Status         : inactive -- no crypto leg carries a target (no alerts)

==============================================================
NEXT CONTRIBUTION
==============================================================

  Next kr        -> LF Global Index
    Current wt (of Reactor Core) : 0.0%
    Target wt (config)           : 25.0%
    Gap                          : +25.0%
    Gate                         : OPEN
    Note: not funded by contributions -- 
    Denominator: 959,126 kr (6 positions carrying a target)

  Recession Mode  [Growth-Trend: S&P < 10m avg AND unemployment > 12m avg, month-end; ON shifts 20% LF Global Index -> cash]
    Recession mode status: OFF  (2026-11: S&P 733 vs 10m avg 731 [above]; unemployment 4.1% vs 12m avg 4.27% [not rising])
    Action: OFF -- targets normal (LF Global Index 25%, cash 10%); LF Global Index is ~239,781 kr below its target.

  Rebalance Check  [existing capital, band: +-30% of each target; cash 10pp absolute]
    Broadcom status: SELL  (28.4% actual vs 20.0% target, gap -8.4%) -- ~19 shares (~80,202 kr)
    Eli Lilly status: HOLD  (27.5% actual vs 25.0% target, gap -2.5%)
    Gold status: SELL  (13.5% actual vs 10.0% target, gap -3.5%) -- ~45 shares (~33,322 kr)
    LF Global Index status: BUY  (0.0% actual vs 25.0% target, gap +25.0%) -- ~385 shares (~239,781 kr)
    Reactor Core Cash status: SELL  (24.6% actual vs 10.0% target, gap -14.6%) -- ~139,938 kr
    Visa status: BUY  (6.1% actual vs 10.0% target, gap +3.9%) -- ~8 shares (~37,240 kr)

  Reactor Core Cash
    Balance        : 235,851 kr  (24.6% vs 10% target)
    Above target   : 139,938 kr
    Action         : deploy -> LF Global Index (~224 shares at 623 kr)

  Crash Plan  [cash 235,851 kr; 3 tranches of 31,971 kr bought in halves, max 2 per holding; trigger 5d <= -10%; caps Broadcom 28%, Eli Lilly 28%, LF Global Index 38%]
    Broadcom status: PAUSED  (5d +11.5%; no crash buys -- operator pause; resume: python crash_plan.py resume "Broadcom")
    Eli Lilly status: ARMED  (5d -4.4%, trigger -10%)
    LF Global Index status: ARMED  (5d +3.5%, trigger -10%)

  Market Watch  [early warnings -- awareness only, no trade; crash plan, band and recession mode act]
    Trend break status: ON  (S&P 727 vs 200d avg 735 (-1.1%); ON = 3 closes in a row below; risk of a 10% drawdown ~4x normal in that state)
    Labour cracking status: OFF  (real-time Sahm -0.03 (>= 0.50); claims 4wk avg 186k, +0% vs 52w low (>= +20%); the path to deep, recession-type falls)
    Curve inverted status: OFF  (10y-3m 5d avg +0.52pp (ON < 0); classic late-cycle warning)
    Volatility stress status: OFF  (VIX 17.4 vs VIX3M 20.3 (ON = above for 3 closes); panic-level stress)
    Oil shock status: OFF  (WTI 1m avg $82, +41% y/y (ON >= +50%); ~2x the base odds of a 15% fall)

  Live Tracking  [Reactor Core C model vs MSCI World URTH, since 2026-12-01 close]
    Reactor Core C : +3.7%  (max drawdown -1.4%, rebalances 0)
    MSCI World URTH: +0.7%  (max drawdown -4.5%)
    Difference     : +2.9% pp  (ahead; through 2026-12-21)
    Your account   : +3.8%  (time-weighted, deposits removed; net deposits -104,580 kr; dividends count as deposits)
    Last bars      : Broadcom 2026-12-18, Eli Lilly 2026-12-18, Gold 2026-12-21, LF Global Index 2026-12-18, MSCI World URTH 2026-12-18, Visa 2026-12-18
    Note           : model at target weights (no contributions, cash 0%); not the account balance
    RC excl. LF    : +4.4%  (max drawdown -1.1%, rebalances 1; LF spread pro rata, cash unchanged)
    RC no LF + Saab: +5.4%  (max drawdown -1.0%, rebalances 0; M2 with LF's 15 points spread pro rata)
    RC no LF + AppLovin: +6.1%  (max drawdown -1.7%, rebalances 0; M2 with LF's 15 points spread pro rata)

==============================================================
  Regime check (2026-12-18): RY=HIGH  BAA=TIGHT  -- no confirmed flip (window=3d)
Building regime labels ...
  Conditions    : {'ry_regime': 'HIGH', 'baa10y_regime': 'TIGHT'}
  Matched dates : 1434  (2004-05-07 - 2026-12-18)  MODERATE

Computing capped 252d distributions for 51 candidates ...
  SNDK      hist=2yr  (below min 10yr, skipped)
  PLTR      hist=6yr  (below min 10yr, skipped)
  LITE      N= 613  mu= +20.9%  sigma= 58.8%  hist=11yr  [SINGLE]
  HOOD      hist=5yr  (below min 10yr, skipped)
  GEV       hist=3yr  (below min 10yr, skipped)
  APP       hist=6yr  (below min 10yr, skipped)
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
  ANET      N= 613  mu=  +4.3%  sigma= 28.4%  hist=13yr  [SINGLE]
  NRG       N=1218  mu= +16.1%  sigma= 27.2%  hist=23yr  [MODERATE]
  CF        excluded (see EXCLUDE_TICKERS)
  WDC       N=1218  mu=  +7.8%  sigma= 32.6%  hist=27yr  [MODERATE]
  BKNG      N=1218  mu= +31.7%  sigma= 50.6%  hist=27yr  [MODERATE]
  CIEN      N=1218  mu= +11.9%  sigma= 26.3%  hist=27yr  [MODERATE]
  DECK      N=1218  mu= +31.1%  sigma= 55.0%  hist=27yr  [MODERATE]
  CMI       N=1218  mu= +23.0%  sigma= 33.6%  hist=27yr  [MODERATE]
  EXV1.DE   no data
  GM        N= 613  mu=  +1.3%  sigma= 14.3%  hist=16yr  [SINGLE]
  COHR      max_up=71%  (M&A / corporate event detected, skipped)
  FTNT      N= 613  mu=  -7.5%  sigma= 10.2%  hist=17yr  [SINGLE]
  GS        N=1218  mu=  +7.5%  sigma= 24.8%  hist=27yr  [MODERATE]
  TPR       N=1218  mu= +12.1%  sigma= 25.0%  hist=26yr  [MODERATE]
  CFG       N= 613  mu=  +7.3%  sigma= 19.1%  hist=12yr  [SINGLE]
  PHAG.L    no data
  SSAB-B.ST  no data
  NVDA      N=1218  mu= +18.9%  sigma= 35.6%  hist=27yr  [MODERATE]
  RL        N=1218  mu= +10.4%  sigma= 26.5%  hist=27yr  [MODERATE]
  FOXA      hist=8yr  (below min 10yr, skipped)
  CEG       hist=5yr  (below min 10yr, skipped)
  ABB.ST    no data
  GRMN      N=1218  mu= +28.9%  sigma= 34.4%  hist=26yr  [MODERATE]
  FIX       N=1218  mu= +10.0%  sigma= 22.6%  hist=27yr  [MODERATE]
  FOX       hist=8yr  (below min 10yr, skipped)
  MPWR      N=1213  mu= +14.2%  sigma= 34.2%  hist=22yr  [MODERATE]
  FCX       N=1218  mu= +12.4%  sigma= 26.3%  hist=27yr  [MODERATE]
  APH       N=1218  mu=  +9.4%  sigma= 19.9%  hist=27yr  [MODERATE]
  TEL2-B.ST  no data
  SI_F      N=1218  mu=  +8.8%  sigma= 20.0%  hist=26yr  [MODERATE]
  EME       N=1218  mu= +10.8%  sigma= 26.8%  hist=27yr  [MODERATE]
  4GLD.DE   no data
  PM        N= 613  mu=  +8.9%  sigma= 12.1%  hist=19yr  [SINGLE]
  PPFB.DE   no data
  GC_F      N=1218  mu=  +7.8%  sigma=  8.0%  hist=26yr  [MODERATE]

Cross-sectional prior mu : +10.8%  (shrinkage target)
Shrinkage lambda         : 100  (asset needs N>>100 to be fully trusted)

Optimizing (50 restarts, 32 candidates) ...

========================================================================
PORTFOLIO OPTIMIZER  --  Regime: RY=HIGH + BAA10Y=TIGHT
========================================================================
  Universe       : top 50 screen candidates + GC_F
  Matched dates  : 1434  MODERATE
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
AVGO peer valuation snapshot -- 2026-12-21

Ticker        Price   TTM EPS   Fwd EPS  Fwd/Trail  Impl.growth   Fwd P/E   PEG(1y)
-----------------------------------------------------------------------------------
AMD         $512.84     $6.65    $17.64      2.65x        +165%    29.07x      0.18
MRVL        $175.20     $3.65     $8.67      2.37x        +137%    20.22x      0.15
AVGO*       $391.05    $13.14    $30.69      2.34x        +134%    12.74x      0.10
NVDA        $141.22     $8.39    $16.62      1.98x         +98%     8.50x      0.09
MU          $806.37   $110.66   $206.04      1.86x         +86%     3.91x      0.05
ASML      $1,434.43    $33.89    $57.03      1.68x         +68%    25.15x      0.37
ANET        $226.20     $3.91     $6.07      1.55x         +55%    37.29x      0.68
TSM         $355.06    $15.54    $23.42      1.51x         +51%    15.16x      0.30
QCOM        $168.85    $10.53    $12.14      1.15x         +15%    13.91x      0.91

* = AVGO

AVGO rank -- growth ratio (highest first): 3 of 9
AVGO rank -- forward P/E (cheapest first): 3 of 9
AVGO rank -- PEG(1y) (cheapest first)    : 3 of 9

Note: PEG(1y) is built on a 1-year forward growth estimate, not the conventional 5-year estimate PEG ratios (including yfinance's own pegRatio field, deliberately not fetched here) normally use. MEMORY.md's 2026-07-06 entry recorded AVGO's PEG as 0.41 alongside a 19.4x forward P/E -- those two never reconciled on the same basis (19.4 / 139% implied growth = 0.14, not 0.41). PEG(1y) above is internally consistent but not comparable to that historical figure or to any 5-year PEG from elsewhere.

AVGO and peers vs their OWN stored history (low percentile = cheap for that name)
Ticker     Fwd P/E   pctile   obs
AMD         29.07x       --    54
ANET        37.29x       --    54
ASML        25.15x       --    54
AVGO        12.74x       --    54
MRVL        20.22x       --    54
MU           3.91x       --    54
NVDA         8.50x       --    54
QCOM        13.91x       --    54
TSM         15.16x       --    54
  accruing -- 54/60 observations needed before a percentile is shown. Started 2026-10-18; cannot be backfilled.
