==============================================================
ASSET UNIVERSE -- REACTOR CORE C -- PORTFOLIO SNAPSHOT
==============================================================================
Position                Shares      Price    Value SEK     Wt    Tgt   Drift
------------------------------------------------------------------------------
  Gold                     141     752 kr   106,007 kr   9.2%  10.0%   -0.8%
  Silver                     -     411 kr         0 kr   0.0%   0.0%   +0.0%
  Eli Lilly                 19  14,359 kr   272,822 kr  23.8%  25.0%   -1.2%
  Walmart                    -   1,297 kr         0 kr   0.0%   0.0%   +0.0%
  Cameco                     -     664 kr         0 kr   0.0%   0.0%   +0.0%
  Vertiv                     -   1,799 kr         0 kr   0.0%   0.0%   +0.0%
  Broadcom                  66   3,664 kr   241,808 kr  21.1%  20.0%   +1.1%
  Visa                      13   4,485 kr    58,300 kr   5.1%  10.0%   -4.9%
  Howmet Aerospace           -   2,447 kr         0 kr   0.0%   0.0%   +0.0%
  Spiltan Räntefond     738.53     153 kr   113,165 kr   9.9%   0.0%   +9.9%
  War Chest                  -     manual        19 kr   0.0%   0.0%   +0.0%
  Reactor Core Cash          -     manual   102,948 kr   9.0%  10.0%   -1.0%
  Virtune Bitcoin            -      81 kr         0 kr   0.0%   0.0%   +0.0%
  Virtune Staked ETH         -      36 kr         0 kr   0.0%   0.0%   +0.0%
  LF Global Index       419.65     602 kr   252,679 kr  22.0%  25.0%   -3.0%
------------------------------------------------------------------------------
  TPV                                        1,147,748 kr
    Reactor Core            781,885 kr  (68.1%)   target 65.0%  drift +3.1%
    Global Index            252,679 kr  (22.0%)   target 25.0%  drift -3.0%
    Home Base               113,165 kr  ( 9.9%)   target 10.0%  drift -0.1%
    Crypto Sleeve                 0 kr  ( 0.0%)   target  0.0%  drift +0.0%
    War Chest                    19 kr  ( 0.0%)   target  0.0%  drift +0.0%

==============================================================
FI@50 PACE TRACKER
==============================================================
  Start  (2025-07-21)  :       925,983 kr
  Now                     :     1,147,748 kr
  Threshold (2026 kr)     :    16,150,000 kr   (indexed 2.0%/yr)
  Trigger now             :    16,455,817 kr
  Trigger @ horizon       :    20,798,454 kr
  Years remaining         :  11.8

  AWAR (trailing)         :  +16.6%
  Required CAGR           :  +25.3%
  Status                  :  BEHIND  (-8.7% margin)

  Projected @ AWAR        :     9,506,236 kr
  vs target               :   -11,292,218 kr  (deficit)

  Scenario         CAGR       Projected     FI date   (incl. 6,000 kr/mo contributions)
  ------------------------------------------------------------------------
  Bear           +10%       5,125,975 kr       ~2056
  Conservative   +15%       8,181,606 kr       ~2046
  Base           +20%      12,954,727 kr       ~2042
  Current AWAR   +17%       9,506,236 kr       ~2044
  Bull           +30%      31,450,742 kr       ~2037

==============================================================
MACRO REGIME
==============================================================

  Feature                 Value   Regime  
  ------------------------------------------
  Nominal 10Y             4.93%   HIGH
  Real Yield             +2.80%   HIGH  ^
  Breakeven               2.09%   MID
  HY OAS                376 bps   WIDE
  IG Credit               1.56%   TIGHT
  Curve 10Y-3M          +51 bps   LOW
  Curve 10Y-2Y          +14 bps   LOW
  SE 10Y                   nan%   --
  USD                     124.6   STRONG

  HY 20d delta  : +56 bps  (widening)
  Confidence    : UNCERTAIN
  Data through  : 2026-12-11

==============================================================
PORTFOLIO SIGNALS
==============================================================

  Base: ry=HIGH  nominal_10y=HIGH  baa10y=TIGHT  usd=STRONG

  Position          Wt    21d   63d   63d med  252d med  W252     N  Note
  ----------------------------------------------------------------------
  Gold            9.2%    LOW   LOW     +0.8%     +0.8%   71%   100  
  Silver          0.0%    LOW   LOW     +0.9%     +0.9%   67%    66  
  Eli Lilly      23.8%    LOW  HIGH     +2.4%     +2.4%   76%    62  
  Walmart         0.0%    MID  HIGH     +0.6%     +0.6%   66%    93  
  Cameco          0.0%    LOW   LOW     +1.7%     +1.7%   63%   139  
  Vertiv          0.0%    LOW   LOW     -1.2%     -1.2%   45%   143  
  Broadcom       21.1%    MID   LOW     -0.7%     -0.7%   43%    72  

==============================================================
TACTICAL RULES
==============================================================

  Silver GSR Tactical
    GSR now        : 85.53  (as of 2026-12-11)
    60d GSR peak   : 87.24
    Fall from peak : 2.0%  (no (need >=5% fall for signal))
    T1 threshold   : 83.36  |  T2: 86.45  |  Exit: 62.56
    Signal         : INACTIVE
    Action         : No action -- hold base

  AVGO Trend Diagnostic  [guard RETIRED as a rotation rule -- PR #88]
    AVGO now       : $350.80  (as of 2026-12-11)
    200d SMA       : $366.77  (-4.4% gap)
    5d ROC         : +10.6%  (gap-down buy level: -10%)
    Signal         : DEFENSIVE  (trigger: MA)  -- informational, no rotation
    LLY stress     : inactive  ($1374.86 vs 200d SMA $1142.95, 5d ROC -3.5%)
    Joint stress   : inactive  -- retired alongside the guard, shown for continuity only
    Action         : No action -- guard retired as a rotation rule (see PR #88); reading is diagnostic only

  AVGO Volatility-Targeted Weight  [RETIRED 2026-08-18 -- diagnostic only]
    Trailing 21d vol : 77.2% (annualized)
    Long-run avg vol : 35.6% (annualized)
    Scalar           : 0.46x  (clipped to [0.30x, 1.30x])
    Would-be weights : Gold 34.0%  AVGO 18.4%  LLY 47.6%
    NOT ACTED ON     : routing + rebalance use the static base (see MEMORY.md)

  AVGO Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $3.91 vs $3.83  (+2.1% surprise)
    TTM EPS (non-GAAP actual)  : $13.14
    Forward EPS (+1yr est.)    : $30.69
    Fwd/Trail ratio (normalized): 2.34x  (mid-pack vs. real AI/semi peers; corrected 2026-07-06 from a GAAP/non-GAAP mismatched 3.22x)
    Revenue (latest qtr, actual): $29.59B  (TTM YoY: +48.7%)
    Next-qtr revenue consensus : $38.80B (implied YoY +100.9%)
    Next earnings  : 2027-03-03
    Reminder       : not_due
    Latest quarter : 2026-10-31
    Beat streak    : 5
    Guidance trend : revising up  (+1yr estimate vs. 90 days ago)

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
    Best candidate : none eligible today (either no ENTER survivors, or all failed the pre-entry tripwire or execution-drift gate)
    Basket-crash   : SNDK (Sandisk Corporation)  $85.59  (sector Technology, -16.5% 5d, 2 peers crashing, drift +0.0%)
    Plan           : buy near $85.59, flat 21d exit, NO stop until +8% gain then trails 8% (no floor before that -- riskier than the extension pathway)
    Open           : run_entry_screen.py --open SNDK <fill_price> <shares> <capital_sek> --entry-type basket_crash

  Crypto Trend Sleeve
    Status         : inactive -- no crypto leg carries a target (no alerts)

==============================================================
NEXT CONTRIBUTION
==============================================================

  Next kr        -> Visa
    Current wt (of Reactor Core) : 5.6%
    Target wt (config)           : 10.0%
    Gap                          : +4.4%
    Gate                         : OPEN
    Note: not funded by contributions -- 
    Denominator: 1,034,564 kr (6 positions carrying a target)

  Recession Mode  [Growth-Trend: S&P < 10m avg AND unemployment > 12m avg, month-end; ON shifts 20% LF Global Index -> cash]
    Recession mode status: OFF  (2026-11: S&P 733 vs 10m avg 731 [above]; unemployment 4.1% vs 12m avg 4.27% [not rising])
    Action: OFF -- targets normal (LF Global Index 25%, cash 10%); LF Global Index is ~5,962 kr below its target.

  Rebalance Check  [existing capital, band: 10pp absolute gap to target]
    Broadcom status: HOLD  (23.4% actual vs 20.0% target, gap -3.4%)
    Eli Lilly status: HOLD  (26.4% actual vs 25.0% target, gap -1.4%)
    Gold status: HOLD  (10.2% actual vs 10.0% target, gap -0.2%)
    LF Global Index status: HOLD  (24.4% actual vs 25.0% target, gap +0.6%)
    Reactor Core Cash status: HOLD  (10.0% actual vs 10.0% target, gap +0.0%)
    Visa status: HOLD  (5.6% actual vs 10.0% target, gap +4.4%)

  Reactor Core Cash
    Balance        : 102,948 kr  (10.0% vs 10% target)
    Shortfall      : 508 kr below target
    Action         : none -- hold. This is the dip sleeve; the AVGO/LLY 5d-ROC trigger spends it, not a contribution.

  Crash Plan  [cash 102,948 kr; 3 tranches of 34,485 kr bought in halves, max 2 per holding; trigger 5d <= -10%; caps Broadcom 25%, Eli Lilly 28%, LF Global Index 38%]
    Broadcom status: PAUSED  (5d +10.6%; no crash buys -- operator pause; resume: python crash_plan.py resume "Broadcom")
    Eli Lilly status: ARMED  (5d -3.5%, trigger -10%)
    LF Global Index status: ARMED  (5d -3.4%, trigger -10%)

  Market Watch  [early warnings -- awareness only, no trade; crash plan, band and recession mode act]
    Trend break status: ON  (S&P 705 vs 200d avg 735 (-4.0%); ON = 3 closes in a row below; risk of a 10% drawdown ~4x normal in that state)
    Labour cracking status: OFF  (real-time Sahm -0.03 (>= 0.50); claims 4wk avg 192k, +0% vs 52w low (>= +20%); the path to deep, recession-type falls)
    Curve inverted status: OFF  (10y-3m 5d avg +0.58pp (ON < 0); classic late-cycle warning)
    Volatility stress status: OFF  (VIX 23.2 vs VIX3M 24.2 (ON = above for 3 closes); panic-level stress)
    Oil shock status: OFF  (WTI 1m avg $83, +41% y/y (ON >= +50%); ~2x the base odds of a 15% fall)

  Live Tracking  [Reactor Core C model vs MSCI World URTH, since 2026-12-01 close]
    Reactor Core C : +1.5%  (max drawdown -1.4%, rebalances 0)
    MSCI World URTH: -2.2%  (max drawdown -3.0%)
    Difference     : +3.7% pp  (ahead; through 2026-12-11)
    Your account   : +1.3%  (time-weighted, deposits removed; net deposits -435 kr; dividends count as deposits)
    Last bars      : Broadcom 2026-12-11, Eli Lilly 2026-12-11, Gold 2026-12-11, LF Global Index 2026-12-11, MSCI World URTH 2026-12-11, Visa 2026-12-11
    Note           : model at target weights (no contributions, cash 0%); not the account balance

==============================================================
  Regime check (2026-12-11): RY=HIGH  BAA=TIGHT  -- no confirmed flip (window=3d)
Building regime labels ...
  Conditions    : {'ry_regime': 'HIGH', 'baa10y_regime': 'TIGHT'}
  Matched dates : 1428  (2004-05-07 - 2026-12-11)  MODERATE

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
  CF        excluded (see EXCLUDE_TICKERS)
  ANET      N= 613  mu=  +4.3%  sigma= 28.4%  hist=12yr  [SINGLE]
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
  FOXA      hist=8yr  (below min 10yr, skipped)
  ABB.ST    no data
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
  Matched dates  : 1428  MODERATE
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
AVGO peer valuation snapshot -- 2026-12-13

Ticker        Price   TTM EPS   Fwd EPS  Fwd/Trail  Impl.growth   Fwd P/E   PEG(1y)
-----------------------------------------------------------------------------------
MU          $756.75    $75.51   $203.59      2.70x        +170%     3.72x      0.02
AMD         $420.28     $6.65    $17.64      2.65x        +165%    23.83x      0.14
MRVL        $148.86     $3.65     $8.66      2.37x        +137%    17.18x      0.13
AVGO*       $350.80    $13.14    $30.69      2.34x        +134%    11.43x      0.09
NVDA        $127.53     $8.39    $16.65      1.98x         +98%     7.66x      0.08
ASML      $1,313.11    $33.89    $56.98      1.68x         +68%    23.04x      0.34
ANET        $189.56     $3.91     $6.04      1.54x         +54%    31.40x      0.58
TSM         $330.97    $15.54    $23.42      1.51x         +51%    14.13x      0.28
QCOM        $155.65    $10.53    $12.14      1.15x         +15%    12.82x      0.84

* = AVGO

AVGO rank -- growth ratio (highest first): 4 of 9
AVGO rank -- forward P/E (cheapest first): 3 of 9
AVGO rank -- PEG(1y) (cheapest first)    : 3 of 9

Note: PEG(1y) is built on a 1-year forward growth estimate, not the conventional 5-year estimate PEG ratios (including yfinance's own pegRatio field, deliberately not fetched here) normally use. MEMORY.md's 2026-07-06 entry recorded AVGO's PEG as 0.41 alongside a 19.4x forward P/E -- those two never reconciled on the same basis (19.4 / 139% implied growth = 0.14, not 0.41). PEG(1y) above is internally consistent but not comparable to that historical figure or to any 5-year PEG from elsewhere.

AVGO and peers vs their OWN stored history (low percentile = cheap for that name)
Ticker     Fwd P/E   pctile   obs
AMD         23.83x       --    48
ANET        31.40x       --    48
ASML        23.04x       --    48
AVGO        11.43x       --    48
MRVL        17.18x       --    48
MU           3.72x       --    48
NVDA         7.66x       --    48
QCOM        12.82x       --    48
TSM         14.13x       --    48
  accruing -- 48/60 observations needed before a percentile is shown. Started 2026-10-18; cannot be backfilled.
