==============================================================
REACTOR CORE -- PORTFOLIO SNAPSHOT
==============================================================================
Position                Shares      Price    Value SEK     Wt    Tgt   Drift
------------------------------------------------------------------------------
  Gold                     234     727 kr   170,039 kr  15.1%  20.0%   -4.9%
  Silver                     -     400 kr         0 kr   0.0%   0.0%   +0.0%
  Eli Lilly                 19  14,311 kr   271,901 kr  24.2%  25.0%   -0.8%
  Walmart                    -   1,335 kr         0 kr   0.0%   0.0%   +0.0%
  Cameco                     -     674 kr         0 kr   0.0%   0.0%   +0.0%
  Vertiv                     -   1,927 kr         0 kr   0.0%   0.0%   +0.0%
  Broadcom                  66   3,328 kr   219,677 kr  19.6%  15.0%   +4.6%
  Visa                       6   4,400 kr    26,403 kr   2.4%   5.0%   -2.6%
  Howmet Aerospace           -   2,271 kr         0 kr   0.0%   0.0%   +0.0%
  Spiltan Räntefond     738.53     153 kr   113,128 kr  10.1%   0.0%  +10.1%
  War Chest                  -     manual        19 kr   0.0%   0.0%   +0.0%
  Reactor Core Cash          -     manual    66,810 kr   5.9%  10.0%   -4.1%
  Virtune Bitcoin            -     100 kr         0 kr   0.0%   0.0%   +0.0%
  Virtune Staked ETH         -      40 kr         0 kr   0.0%   0.0%   +0.0%
  LF Global Index       419.65     608 kr   255,071 kr  22.7%  25.0%   -2.3%
------------------------------------------------------------------------------
  TPV                                        1,123,047 kr
    Reactor Core            754,829 kr  (67.2%)   target 65.0%  drift +2.2%
    Global Index            255,071 kr  (22.7%)   target 25.0%  drift -2.3%
    Home Base               113,128 kr  (10.1%)   target 10.0%  drift +0.1%
    Crypto Sleeve                 0 kr  ( 0.0%)   target  0.0%  drift +0.0%
    War Chest                    19 kr  ( 0.0%)   target  0.0%  drift +0.0%

==============================================================
FI@50 PACE TRACKER
==============================================================
  Start  (2025-07-21)  :       925,983 kr
  Now                     :     1,123,047 kr
  Threshold (2026 kr)     :    16,150,000 kr   (indexed 2.0%/yr)
  Trigger now             :    16,445,114 kr
  Trigger @ horizon       :    20,798,454 kr
  Years remaining         :  11.9

  AWAR (trailing)         :  +15.2%
  Required CAGR           :  +25.4%
  Status                  :  BEHIND  (-10.2% margin)

  Projected @ AWAR        :     8,244,927 kr
  vs target               :   -12,553,527 kr  (deficit)

  Scenario         CAGR       Projected     FI date   (incl. 6,000 kr/mo contributions)
  ------------------------------------------------------------------------
  Bear           +10%       5,067,939 kr       ~2056
  Conservative   +15%       8,092,058 kr       ~2046
  Base           +20%      12,820,283 kr       ~2042
  Current AWAR   +15%       8,244,927 kr       ~2046
  Bull           +30%      31,170,752 kr       ~2037

==============================================================
MACRO REGIME
==============================================================

  Feature                 Value   Regime  
  ------------------------------------------
  Nominal 10Y             4.94%   HIGH
  Real Yield             +2.79%   HIGH  ^
  Breakeven               2.15%   MID
  HY OAS                368 bps   WIDE
  IG Credit               1.56%   TIGHT
  Curve 10Y-3M          +61 bps   LOW
  Curve 10Y-2Y          +19 bps   LOW
  SE 10Y                  3.17%   MID
  USD                     124.0   STRONG

  HY 20d delta  : +42 bps  (widening)
  Confidence    : HIGH
  Data through  : 2026-11-30

==============================================================
PORTFOLIO SIGNALS
==============================================================

  Base: ry=HIGH  nominal_10y=HIGH  baa10y=TIGHT  usd=STRONG

  Position          Wt    21d   63d   63d med  252d med  W252     N  Note
  ----------------------------------------------------------------------
  Gold           15.1%    LOW   LOW     +0.8%     +0.8%   72%   103  
  Silver          0.0%    LOW   LOW     +0.9%     +0.9%   66%    67  
  Eli Lilly      24.2%    MID  HIGH     -0.9%     -0.9%   39%    80  
  Walmart         0.0%   HIGH  HIGH     +0.9%     +0.9%   63%   192  
  Cameco          0.0%    LOW   LOW     +1.7%     +1.7%   63%   140  
  Vertiv          0.0%    LOW   LOW     -1.2%     -1.2%   46%   145  
  Broadcom       19.6%    LOW   LOW     +2.1%     +2.1%   68%   141  

==============================================================
TACTICAL RULES
==============================================================

  Silver GSR Tactical
    GSR now        : 85.41  (as of 2026-11-30)
    60d GSR peak   : 87.24
    Fall from peak : 2.1%  (no (need >=5% fall for signal))
    T1 threshold   : 83.36  |  T2: 86.45  |  Exit: 62.56
    Signal         : INACTIVE
    Action         : No action -- hold base

  AVGO Trend Diagnostic  [guard RETIRED as a rotation rule -- PR #88]
    AVGO now       : $324.30  (as of 2026-11-30)
    200d SMA       : $366.78  (-11.6% gap)
    5d ROC         : +6.5%  (gap-down buy level: -10%)
    Signal         : DEFENSIVE  (trigger: MA)  -- informational, no rotation
    LLY stress     : inactive  ($1394.32 vs 200d SMA $1126.23, 5d ROC +3.5%)
    Joint stress   : inactive  -- retired alongside the guard, shown for continuity only
    Action         : No action -- guard retired as a rotation rule (see PR #88); reading is diagnostic only

  AVGO Volatility-Targeted Weight  [RETIRED 2026-08-18 -- diagnostic only]
    Trailing 21d vol : 83.8% (annualized)
    Long-run avg vol : 35.5% (annualized)
    Scalar           : 0.42x  (clipped to [0.30x, 1.30x])
    Would-be weights : Gold 34.6%  AVGO 17.0%  LLY 48.4%
    NOT ACTED ON     : routing + rebalance use the static base (see MEMORY.md)

  AVGO Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $3.32 vs $3.24  (+2.5% surprise)
    TTM EPS (non-GAAP actual)  : $9.76
    Forward EPS (+1yr est.)    : $19.31
    Fwd/Trail ratio (normalized): 1.98x  (mid-pack vs. real AI/semi peers; corrected 2026-07-06 from a GAAP/non-GAAP mismatched 3.22x)
    Revenue (latest qtr, actual): $29.59B  (TTM YoY: +48.7%)
    Next-qtr revenue consensus : $34.91B (implied YoY +93.8%)
    Next earnings  : 2026-12-09
    Reminder       : not_due
    Latest quarter : 2026-07-31
    Beat streak    : 4
    Guidance trend : revising down  (+1yr estimate vs. 90 days ago)

  LLY Earnings Checkpoint
    Latest qtr EPS (actual vs est.): $7.48 vs $6.35  (+17.9% surprise)
    TTM EPS (non-GAAP actual)  : $31.95
    Forward EPS (+1yr est.)    : $51.08
    Fwd/Trail ratio (normalized): 1.60x  (baseline established 2026-07-06)
    Revenue (latest qtr, actual): $24.40B  (TTM YoY: +45.5%)
    Next-qtr revenue consensus : $24.73B (implied YoY +28.2%)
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
    Best candidate : DECK (Deckers Outdoor Corporation)  $83.42  (ext +0.4%, 21d med +2.0%, ave +1.7%, win 57.9%, div ROBUST, drift +0.0%)
    Plan           : buy near $83.42, hold ~21d, stop = MA50-5% then trails 3% once +5% gain
    Open           : run_entry_screen.py --open DECK <fill_price> <shares> <capital_sek>
    VIX review     : 21.96  (71% percentile, falling) -- for review, not a gate
    Basket-crash   : none eligible today

  Crypto Trend Sleeve
    Status         : inactive -- no crypto leg carries a target (no alerts)

==============================================================
NEXT CONTRIBUTION
==============================================================

  Next kr        -> Reactor Core Cash
    Current wt (of Reactor Core) : 6.6%
    Target wt (config)           : 10.0%
    Gap                          : +3.4%
    Gate                         : OPEN
    Note: not funded by contributions -- 
    Denominator: 1,009,900 kr (6 positions carrying a target)

  Recession Mode  [Growth-Trend: S&P < 10m avg AND unemployment > 12m avg, month-end; ON shifts 20% LF Global Index -> cash]
    Recession mode status: OFF  (2026-11: S&P 733 vs 10m avg 731 [above]; unemployment 4.2% vs 12m avg 4.27% [not rising])
    Action: OFF -- targets normal (LF Global Index 25%, cash 10%); LF Global Index is ~0 kr below its target.

  Rebalance Check  [existing capital, band: 10pp absolute gap to target]
    Broadcom status: HOLD  (21.8% actual vs 15.0% target, gap -6.8%)
    Eli Lilly status: HOLD  (26.9% actual vs 25.0% target, gap -1.9%)
    Gold status: HOLD  (16.8% actual vs 20.0% target, gap +3.2%)
    LF Global Index status: HOLD  (25.3% actual vs 25.0% target, gap -0.3%)
    Reactor Core Cash status: HOLD  (6.6% actual vs 10.0% target, gap +3.4%)
    Visa status: HOLD  (2.6% actual vs 5.0% target, gap +2.4%)

  Reactor Core Cash
    Balance        : 66,810 kr  (6.6% vs 10% target)
    Shortfall      : 34,180 kr below target
    Action         : none -- hold. This is the dip sleeve; the AVGO/LLY 5d-ROC trigger spends it, not a contribution.

  Crash Plan  [cash 66,810 kr; 3 tranches of 33,663 kr bought in halves, max 2 per holding; trigger 5d <= -10%; caps Broadcom 25%, Eli Lilly 28%, LF Global Index 38%]
    Broadcom status: PAUSED  (5d +6.5%; no crash buys -- operator pause; resume: python crash_plan.py resume "Broadcom")
    Eli Lilly status: ARMED  (5d +3.5%, trigger -10%)
    LF Global Index status: ARMED  (5d +5.6%, trigger -10%)

  Market Watch  [early warnings -- awareness only, no trade; crash plan, band and recession mode act]
    Trend break status: OFF  (S&P 733 vs 200d avg 733 (+0.0%); ON = 3 closes in a row below; risk of a 10% drawdown ~4x normal in that state)
    Labour cracking status: OFF  (real-time Sahm 0.00 (>= 0.50); claims 4wk avg 195k, +1% vs 52w low (>= +20%); the path to deep, recession-type falls)
    Curve inverted status: OFF  (10y-3m 5d avg +0.56pp (ON < 0); classic late-cycle warning)
    Volatility stress status: OFF  (VIX 22.0 vs VIX3M 22.6 (ON = above for 3 closes); panic-level stress)
    Oil shock status: OFF  (WTI 1m avg $86, +45% y/y (ON >= +50%); ~2x the base odds of a 15% fall)

==============================================================
  Regime check (2026-11-30): RY=HIGH  BAA=TIGHT  -- no confirmed flip (window=3d)
Building regime labels ...
  Conditions    : {'ry_regime': 'HIGH', 'baa10y_regime': 'TIGHT'}
  Matched dates : 1439  (2004-05-07 - 2026-11-30)  MODERATE

Computing capped 252d distributions for 51 candidates ...
  SNDK      hist=2yr  (below min 10yr, skipped)
  PLTR      hist=6yr  (below min 10yr, skipped)
  LITE      N= 620  mu= +50.2%  sigma= 61.0%  hist=11yr  [SINGLE]
  HOOD      hist=5yr  (below min 10yr, skipped)
  APP       hist=6yr  (below min 10yr, skipped)
  GEV       hist=3yr  (below min 10yr, skipped)
  CVNA      hist=10yr  (below min 10yr, skipped)
  HWM       N= 620  mu= +22.0%  sigma= 20.8%  hist=10yr  [SINGLE]
  VRT       hist=8yr  (below min 10yr, skipped)
  AVGO      N= 620  mu= +26.0%  sigma= 34.1%  hist=17yr  [SINGLE]
  TRGP      N= 620  mu=  +4.0%  sigma= 16.2%  hist=16yr  [SINGLE]
  DELL      N= 620  mu=  +5.1%  sigma= 18.8%  hist=10yr  [SINGLE]
  IBKR      N= 729  mu=  +6.4%  sigma= 18.7%  hist=20yr  [THIN]
  VST       N= 620  mu= +12.4%  sigma= 22.4%  hist=10yr  [SINGLE]
  STLD      N=1238  mu= +16.1%  sigma= 30.2%  hist=27yr  [MODERATE]
  PWR       N=1238  mu= +20.4%  sigma= 27.5%  hist=27yr  [MODERATE]
  NRG       N=1238  mu= +22.8%  sigma= 28.1%  hist=23yr  [MODERATE]
  CF        excluded (see EXCLUDE_TICKERS)
  ANET      N= 620  mu= +21.2%  sigma= 25.6%  hist=12yr  [SINGLE]
  DECK      N=1238  mu= +31.4%  sigma= 53.6%  hist=27yr  [MODERATE]
  CIEN      N=1238  mu= +21.2%  sigma= 27.4%  hist=27yr  [MODERATE]
  BKNG      N=1238  mu= +34.1%  sigma= 48.6%  hist=27yr  [MODERATE]
  WDC       N=1238  mu= +21.7%  sigma= 38.8%  hist=27yr  [MODERATE]
  GM        N= 620  mu=  +7.5%  sigma= 13.0%  hist=16yr  [SINGLE]
  EXV1.DE   no data
  CMI       N=1238  mu= +26.6%  sigma= 30.0%  hist=27yr  [MODERATE]
  COHR      max_up=71%  (M&A / corporate event detected, skipped)
  FTNT      N= 620  mu=  -9.7%  sigma= 10.6%  hist=17yr  [SINGLE]
  GS        N=1238  mu= +12.2%  sigma= 24.0%  hist=27yr  [MODERATE]
  CFG       N= 620  mu= +15.3%  sigma= 13.3%  hist=12yr  [SINGLE]
  PHAG.L    no data
  NVDA      N=1238  mu= +24.2%  sigma= 32.4%  hist=27yr  [MODERATE]
  TPR       N=1238  mu= +19.0%  sigma= 31.0%  hist=26yr  [MODERATE]
  CEG       hist=5yr  (below min 10yr, skipped)
  ABB.ST    no data
  RL        N=1238  mu= +15.7%  sigma= 26.4%  hist=27yr  [MODERATE]
  SSAB-B.ST  no data
  FOXA      hist=8yr  (below min 10yr, skipped)
  GRMN      N=1238  mu= +31.5%  sigma= 31.9%  hist=26yr  [MODERATE]
  FIX       N=1238  mu= +20.4%  sigma= 27.4%  hist=27yr  [MODERATE]
  FOX       hist=8yr  (below min 10yr, skipped)
  APH       N=1238  mu= +17.2%  sigma= 24.2%  hist=27yr  [MODERATE]
  FCX       N=1238  mu= +16.6%  sigma= 22.9%  hist=27yr  [MODERATE]
  EME       N=1238  mu= +17.2%  sigma= 25.9%  hist=27yr  [MODERATE]
  TEL2-B.ST  no data
  MPWR      N=1230  mu= +20.2%  sigma= 32.3%  hist=22yr  [MODERATE]
  PM        N= 620  mu= +10.6%  sigma= 13.7%  hist=19yr  [SINGLE]
  SI_F      N=1238  mu= +13.3%  sigma= 20.9%  hist=26yr  [MODERATE]
  DASH      hist=6yr  (below min 10yr, skipped)
  4GLD.DE   no data
  GC_F      N=1238  mu= +10.4%  sigma= 10.8%  hist=26yr  [MODERATE]

Cross-sectional prior mu : +18.2%  (shrinkage target)
Shrinkage lambda         : 100  (asset needs N>>100 to be fully trusted)

Optimizing (50 restarts, 32 candidates) ...

========================================================================
PORTFOLIO OPTIMIZER  --  Regime: RY=HIGH + BAA10Y=TIGHT
========================================================================
  Universe       : top 50 screen candidates + GC_F
  Matched dates  : 1439  MODERATE
  Shrinkage      : lambda=100  prior=+18.2%

  Ticker     Weight   mu(raw)   mu(shr)    sigma      N   Hist       Div
  -----------------------------------------------------------------
  GRMN        32.3%    +31.5%    +30.5%    31.9%   1238    26yr  MODERATE
  LITE        27.9%    +50.2%    +37.6%    61.0%    620    11yr    SINGLE
  BKNG        23.9%    +34.1%    +32.9%    48.6%   1238    27yr  MODERATE
  DECK        10.9%    +31.4%    +30.4%    53.6%   1238    27yr  MODERATE
  GC_F         5.0%    +10.4%    +11.0%    10.8%   1238    26yr  MODERATE  [gold]

  Active positions   : 5  (weight >= 1%)
  Equal-weight g(w)  : +18.5%  (benchmark)
  Optimized g(w)     : +29.3%

  WARNING: only 5 active positions — below recommended minimum of 6.
  Consider reducing MAX_W or increasing N_CANDIDATES.

  NOTE: g(w) is an approximation. mu/sigma are regime-conditional,
  capped at regime end. Shrinkage applied for short-history assets.
========================================================================
AVGO peer valuation snapshot -- 2026-12-01

Ticker        Price   TTM EPS   Fwd EPS  Fwd/Trail  Impl.growth   Fwd P/E   PEG(1y)
-----------------------------------------------------------------------------------
MU          $690.46    $75.51   $203.99      2.70x        +170%     3.38x      0.02
AMD         $427.78     $6.65    $17.61      2.65x        +165%    24.30x      0.15
MRVL        $144.93     $3.30     $7.38      2.24x        +124%    19.65x      0.16
NVDA        $152.55     $8.39    $16.61      1.98x         +98%     9.19x      0.09
AVGO*       $324.30     $9.76    $19.31      1.98x         +98%    16.80x      0.17
ASML      $1,316.13    $33.89    $56.98      1.68x         +68%    23.10x      0.34
ANET        $182.13     $3.91     $6.04      1.54x         +54%    30.17x      0.55
TSM         $365.37    $15.54    $23.42      1.51x         +51%    15.60x      0.31
QCOM        $170.73    $10.53    $12.18      1.16x         +16%    14.02x      0.89

* = AVGO

AVGO rank -- growth ratio (highest first): 5 of 9
AVGO rank -- forward P/E (cheapest first): 5 of 9
AVGO rank -- PEG(1y) (cheapest first)    : 5 of 9

Note: PEG(1y) is built on a 1-year forward growth estimate, not the conventional 5-year estimate PEG ratios (including yfinance's own pegRatio field, deliberately not fetched here) normally use. MEMORY.md's 2026-07-06 entry recorded AVGO's PEG as 0.41 alongside a 19.4x forward P/E -- those two never reconciled on the same basis (19.4 / 139% implied growth = 0.14, not 0.41). PEG(1y) above is internally consistent but not comparable to that historical figure or to any 5-year PEG from elsewhere.

AVGO and peers vs their OWN stored history (low percentile = cheap for that name)
Ticker     Fwd P/E   pctile   obs
AMD         24.30x       --    36
ANET        30.17x       --    36
ASML        23.10x       --    36
AVGO        16.80x       --    36
MRVL        19.65x       --    36
MU           3.38x       --    36
NVDA         9.19x       --    36
QCOM        14.02x       --    36
TSM         15.60x       --    36
  accruing -- 36/60 observations needed before a percentile is shown. Started 2026-10-18; cannot be backfilled.
