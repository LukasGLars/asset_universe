==============================================================
ASSET UNIVERSE -- REACTOR CORE C -- PORTFOLIO SNAPSHOT
==============================================================================
Position                Shares      Price    Value SEK     Wt    Tgt   Drift
------------------------------------------------------------------------------
  Gold                     141     753 kr   106,158 kr   9.4%  10.0%   -0.6%
  Silver                     -     423 kr         0 kr   0.0%   0.0%   +0.0%
  Eli Lilly                 19  14,822 kr   281,618 kr  24.8%  25.0%   -0.2%
  Walmart                    -   1,304 kr         0 kr   0.0%   0.0%   +0.0%
  Cameco                     -     675 kr         0 kr   0.0%   0.0%   +0.0%
  Vertiv                     -   1,813 kr         0 kr   0.0%   0.0%   +0.0%
  Broadcom                  66   3,219 kr   212,436 kr  18.7%  20.0%   -1.3%
  Visa                      13   4,498 kr    58,480 kr   5.2%  10.0%   -4.8%
  Howmet Aerospace           -   2,360 kr         0 kr   0.0%   0.0%   +0.0%
  Spiltan Räntefond     738.53     153 kr   113,194 kr  10.0%   0.0%  +10.0%
  War Chest                  -     manual        19 kr   0.0%   0.0%   +0.0%
  Reactor Core Cash          -     manual   102,948 kr   9.1%  10.0%   -0.9%
  Virtune Bitcoin            -      81 kr         0 kr   0.0%   0.0%   +0.0%
  Virtune Staked ETH         -      36 kr         0 kr   0.0%   0.0%   +0.0%
  LF Global Index       419.65     616 kr   258,474 kr  22.8%  25.0%   -2.2%
------------------------------------------------------------------------------
  TPV                                        1,133,327 kr
    Reactor Core            761,639 kr  (67.2%)   target 65.0%  drift +2.2%
    Global Index            258,474 kr  (22.8%)   target 25.0%  drift -2.2%
    Home Base               113,194 kr  (10.0%)   target 10.0%  drift -0.0%
    Crypto Sleeve                 0 kr  ( 0.0%)   target  0.0%  drift +0.0%
    War Chest                    19 kr  ( 0.0%)   target  0.0%  drift +0.0%

==============================================================
FI@50 PACE TRACKER
==============================================================
  Start  (2025-07-21)  :       925,983 kr
  Now                     :     1,133,327 kr
  Threshold (2026 kr)     :    16,150,000 kr   (indexed 2.0%/yr)
  Trigger now             :    16,451,356 kr
  Trigger @ horizon       :    20,798,454 kr
  Years remaining         :  11.8

  AWAR (trailing)         :  +15.7%
  Required CAGR           :  +25.4%
  Status                  :  BEHIND  (-9.6% margin)

  Projected @ AWAR        :     8,696,369 kr
  vs target               :   -12,102,085 kr  (deficit)

  Scenario         CAGR       Projected     FI date   (incl. 6,000 kr/mo contributions)
  ------------------------------------------------------------------------
  Bear           +10%       5,089,081 kr       ~2056
  Conservative   +15%       8,122,812 kr       ~2046
  Base           +20%      12,863,202 kr       ~2042
  Current AWAR   +16%       8,696,369 kr       ~2045
  Bull           +30%      31,242,695 kr       ~2037

==============================================================
MACRO REGIME
==============================================================

  Feature                 Value   Regime  
  ------------------------------------------
  Nominal 10Y             5.01%   HIGH
  Real Yield             +2.90%   HIGH  ^
  Breakeven               2.12%   MID
  HY OAS                355 bps   WIDE
  IG Credit               1.56%   TIGHT
  Curve 10Y-3M          +64 bps   LOW
  Curve 10Y-2Y          +22 bps   LOW
  SE 10Y                   nan%   --
  USD                     124.6   STRONG

  HY 20d delta  : +7 bps  (widening)
  Confidence    : HIGH
  Data through  : 2026-12-07

==============================================================
PORTFOLIO SIGNALS
==============================================================

  Base: ry=HIGH  nominal_10y=HIGH  baa10y=TIGHT  usd=STRONG

  Position          Wt    21d   63d   63d med  252d med  W252     N  Note
  ----------------------------------------------------------------------
  Gold            9.4%    LOW   LOW     +0.8%     +0.8%   71%   101  
  Silver          0.0%    LOW   LOW     +0.9%     +0.9%   66%    67  
  Eli Lilly      24.8%   HIGH  HIGH     -0.5%     -0.5%   44%   176  
  Walmart         0.0%    LOW  HIGH     +1.2%     +1.2%   77%    44  
  Cameco          0.0%    LOW   LOW     +1.7%     +1.7%   63%   139  
  Vertiv          0.0%    LOW   LOW     -1.2%     -1.2%   45%   143  
  Broadcom       18.7%    MID   LOW     -0.9%     -0.9%   41%    70  

==============================================================
TACTICAL RULES
==============================================================

  Silver GSR Tactical
    GSR now        : 83.66  (as of 2026-12-07)
    60d GSR peak   : 87.24
    Fall from peak : 4.1%  (no (need >=5% fall for signal))
    T1 threshold   : 83.36  |  T2: 86.45  |  Exit: 62.56
    Signal         : INACTIVE
    Action         : No action -- hold base

  AVGO Trend Diagnostic  [guard RETIRED as a rotation rule -- PR #88]
    AVGO now       : $310.22  (as of 2026-12-07)
    200d SMA       : $366.79  (-15.4% gap)
    5d ROC         : -4.3%  (gap-down buy level: -10%)
    Signal         : DEFENSIVE  (trigger: MA)  -- informational, no rotation
    LLY stress     : inactive  ($1428.54 vs 200d SMA $1135.78, 5d ROC +2.5%)
    Joint stress   : inactive  -- retired alongside the guard, shown for continuity only
    Action         : No action -- guard retired as a rotation rule (see PR #88); reading is diagnostic only

  AVGO Volatility-Targeted Weight  [RETIRED 2026-08-18 -- diagnostic only]
    Trailing 21d vol : 79.1% (annualized)
    Long-run avg vol : 35.6% (annualized)
    Scalar           : 0.45x  (clipped to [0.30x, 1.30x])
    Would-be weights : Gold 34.2%  AVGO 18.0%  LLY 47.8%
    NOT ACTED ON     : routing + rebalance use the static base (see MEMORY.md)

  AVGO Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $3.32 vs $3.24  (+2.5% surprise)
    TTM EPS (non-GAAP actual)  : $9.76
    Forward EPS (+1yr est.)    : $19.28
    Fwd/Trail ratio (normalized): 1.98x  (mid-pack vs. real AI/semi peers; corrected 2026-07-06 from a GAAP/non-GAAP mismatched 3.22x)
    Revenue (latest qtr, actual): $29.59B  (TTM YoY: +48.7%)
    Next-qtr revenue consensus : $34.89B (implied YoY +93.7%)
    Next earnings  : 2026-12-09
    Reminder       : DUE
    Latest quarter : 2026-07-31
    Beat streak    : 4
    Guidance trend : flat  (+1yr estimate vs. 90 days ago)

  LLY Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $7.48 vs $6.35  (+17.9% surprise)
    TTM EPS (non-GAAP actual)  : $31.95
    Forward EPS (+1yr est.)    : $50.82
    Fwd/Trail ratio (normalized): 1.59x  (baseline established 2026-07-06)
    Revenue (latest qtr, actual): $24.40B  (TTM YoY: +45.5%)
    Next-qtr revenue consensus : $24.79B (implied YoY +28.5%)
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
      Auto-read  : already_recorded FY26Q3 (8-K 2026-09-02)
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
    Best candidate : TRGP (Targa Resources Corp.)  $309.38  (ext +6.5%, 21d med +1.9%, ave +2.3%, win 64.9%, div THIN, drift -0.0%)
    Plan           : buy near $309.38, hold ~21d, stop = MA50-5% then trails 3% once +5% gain
    Open           : run_entry_screen.py --open TRGP <fill_price> <shares> <capital_sek>
    VIX review     : 23.26  (76% percentile, spiking) -- for review, not a gate
    Basket-crash   : none eligible today

  Crypto Trend Sleeve
    Status         : inactive -- no crypto leg carries a target (no alerts)

==============================================================
NEXT CONTRIBUTION
==============================================================

  Next kr        -> Visa
    Current wt (of Reactor Core) : 5.7%
    Target wt (config)           : 10.0%
    Gap                          : +4.3%
    Gate                         : OPEN
    Note: not funded by contributions -- 
    Denominator: 1,020,114 kr (6 positions carrying a target)

  Recession Mode  [Growth-Trend: S&P < 10m avg AND unemployment > 12m avg, month-end; ON shifts 20% LF Global Index -> cash]
    Recession mode status: OFF  (2026-11: S&P 733 vs 10m avg 731 [above]; unemployment 4.1% vs 12m avg 4.27% [not rising])
    Action: OFF -- targets normal (LF Global Index 25%, cash 10%); LF Global Index is ~0 kr below its target.

  Rebalance Check  [existing capital, band: 10pp absolute gap to target]
    Broadcom status: HOLD  (20.8% actual vs 20.0% target, gap -0.8%)
    Eli Lilly status: HOLD  (27.6% actual vs 25.0% target, gap -2.6%)
    Gold status: HOLD  (10.4% actual vs 10.0% target, gap -0.4%)
    LF Global Index status: HOLD  (25.3% actual vs 25.0% target, gap -0.3%)
    Reactor Core Cash status: HOLD  (10.1% actual vs 10.0% target, gap -0.1%)
    Visa status: HOLD  (5.7% actual vs 10.0% target, gap +4.3%)

  Reactor Core Cash
    Balance        : 102,948 kr  (10.1% vs 10% target)
    Above target   : 937 kr
    Action         : deploy -> Visa

  Crash Plan  [cash 102,948 kr; 3 tranches of 34,004 kr bought in halves, max 2 per holding; trigger 5d <= -10%; caps Broadcom 25%, Eli Lilly 28%, LF Global Index 38%]
    Broadcom status: PAUSED  (5d -4.3%; no crash buys -- operator pause; resume: python crash_plan.py resume "Broadcom")
    Eli Lilly status: ARMED  (5d +2.5%, trigger -10%)
    LF Global Index status: ARMED  (5d +1.3%, trigger -10%)

  Market Watch  [early warnings -- awareness only, no trade; crash plan, band and recession mode act]
    Trend break status: OFF  (S&P 721 vs 200d avg 734 (-1.7%); ON = 3 closes in a row below; risk of a 10% drawdown ~4x normal in that state)
    Labour cracking status: OFF  (real-time Sahm -0.03 (>= 0.50); claims 4wk avg 193k, +0% vs 52w low (>= +20%); the path to deep, recession-type falls)
    Curve inverted status: OFF  (10y-3m 5d avg +0.71pp (ON < 0); classic late-cycle warning)
    Volatility stress status: OFF  (VIX 23.3 vs VIX3M 23.8 (ON = above for 3 closes); panic-level stress)
    Oil shock status: OFF  (WTI 1m avg $84, +42% y/y (ON >= +50%); ~2x the base odds of a 15% fall)

  Live Tracking  [Reactor Core C model vs LF Global Index, since 2026-12-01 close]
    Reactor Core C : +0.1%  (max drawdown -1.2%, rebalances 0)
    LF Global Index: -0.3%  (max drawdown -1.2%)
    Difference     : +0.4% pp  (ahead; through 2026-12-07)
    Your account   : -0.0%  (time-weighted, deposits removed; net deposits -435 kr; dividends count as deposits)
    Last bars      : Broadcom 2026-12-07, Eli Lilly 2026-12-07, Gold 2026-12-07, LF Global Index 2026-12-04, Visa 2026-12-07
    Note           : model at target weights (no contributions, cash 0%); not the account balance

==============================================================
  Regime check (2026-12-07): RY=HIGH  BAA=TIGHT  -- no confirmed flip (window=3d)
Building regime labels ...
  Conditions    : {'ry_regime': 'HIGH', 'baa10y_regime': 'TIGHT'}
  Matched dates : 1424  (2004-05-07 - 2026-12-07)  MODERATE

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
  VST       N= 613  mu=  -0.8%  sigma= 22.5%  hist=10yr  [SINGLE]
  PWR       N=1218  mu= +16.0%  sigma= 30.0%  hist=27yr  [MODERATE]
  NRG       N=1218  mu= +16.1%  sigma= 27.2%  hist=23yr  [MODERATE]
  ANET      N= 613  mu=  +4.3%  sigma= 28.4%  hist=12yr  [SINGLE]
  CF        excluded (see EXCLUDE_TICKERS)
  DECK      N=1218  mu= +31.1%  sigma= 55.0%  hist=27yr  [MODERATE]
  BKNG      N=1218  mu= +31.7%  sigma= 50.6%  hist=27yr  [MODERATE]
  CIEN      N=1218  mu= +11.9%  sigma= 26.3%  hist=27yr  [MODERATE]
  WDC       N=1218  mu=  +7.8%  sigma= 32.6%  hist=27yr  [MODERATE]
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
  PM        N= 613  mu=  +8.9%  sigma= 12.1%  hist=19yr  [SINGLE]
  SI_F      N=1218  mu=  +8.8%  sigma= 20.0%  hist=26yr  [MODERATE]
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
  Matched dates  : 1424  MODERATE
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
AVGO peer valuation snapshot -- 2026-12-08

Ticker        Price   TTM EPS   Fwd EPS  Fwd/Trail  Impl.growth   Fwd P/E   PEG(1y)
-----------------------------------------------------------------------------------
MU          $678.12    $75.51   $204.72      2.71x        +171%     3.31x      0.02
AMD         $428.69     $6.65    $17.61      2.65x        +165%    24.35x      0.15
MRVL        $146.71     $4.07     $8.65      2.13x        +113%    16.95x      0.15
NVDA        $130.87     $8.39    $16.61      1.98x         +98%     7.88x      0.08
AVGO*       $310.22     $9.76    $19.28      1.98x         +98%    16.09x      0.16
ASML      $1,333.57    $33.89    $56.98      1.68x         +68%    23.40x      0.34
ANET        $191.20     $3.91     $6.04      1.54x         +54%    31.67x      0.58
TSM         $340.80    $15.54    $23.42      1.51x         +51%    14.55x      0.29
QCOM        $155.93    $10.53    $12.14      1.15x         +15%    12.84x      0.84

* = AVGO

AVGO rank -- growth ratio (highest first): 5 of 9
AVGO rank -- forward P/E (cheapest first): 5 of 9
AVGO rank -- PEG(1y) (cheapest first)    : 5 of 9

Note: PEG(1y) is built on a 1-year forward growth estimate, not the conventional 5-year estimate PEG ratios (including yfinance's own pegRatio field, deliberately not fetched here) normally use. MEMORY.md's 2026-07-06 entry recorded AVGO's PEG as 0.41 alongside a 19.4x forward P/E -- those two never reconciled on the same basis (19.4 / 139% implied growth = 0.14, not 0.41). PEG(1y) above is internally consistent but not comparable to that historical figure or to any 5-year PEG from elsewhere.

AVGO and peers vs their OWN stored history (low percentile = cheap for that name)
Ticker     Fwd P/E   pctile   obs
AMD         24.35x       --    43
ANET        31.67x       --    43
ASML        23.40x       --    43
AVGO        16.09x       --    43
MRVL        16.95x       --    43
MU           3.31x       --    43
NVDA         7.88x       --    43
QCOM        12.84x       --    43
TSM         14.55x       --    43
  accruing -- 43/60 observations needed before a percentile is shown. Started 2026-10-18; cannot be backfilled.
