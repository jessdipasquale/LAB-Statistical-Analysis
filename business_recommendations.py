import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import date

np.random.seed(42)
OUTPUT_DIR = "/Users/user/Desktop/Ironhack/Week7/LAB | Statistical Analysis/"

df        = pd.read_csv(OUTPUT_DIR + 'marketing_data.csv', parse_dates=['Date'])
agg       = pd.read_csv(OUTPUT_DIR + 'channel_summary.csv')
cpa_res   = pd.read_csv(OUTPUT_DIR + 'cpa_ttest_results.csv')
fisher_res = pd.read_csv(OUTPUT_DIR + 'fisher_results.csv')

channels  = sorted(df['Channel'].unique().tolist())

# ─────────────────────────────────────────────────────────────────────────────
# 1. SUMMARY OF SIGNIFICANT FINDINGS
# ─────────────────────────────────────────────────────────────────────────────
sig_cpa   = cpa_res[cpa_res['significant_fdr'] == True]
sig_fish  = fisher_res[fisher_res['significant_fdr'] == True]

print('=' * 65)
print('SIGNIFICANT FINDINGS (FDR-CORRECTED)')
print('=' * 65)

print(f'\nCPA (t-test): {len(sig_cpa)} significant pairs out of {len(cpa_res)}')
if len(sig_cpa) == 0:
    print('  → No channel has a statistically different CPA from any other.')
    print('    All Cohen\'s d values are negligible (<0.02). CPA is uniform across channels.')

print(f'\nConversion Rate (Fisher): {len(sig_fish)} significant pairs out of {len(fisher_res)}')
if len(sig_fish) > 0:
    print('  Significant pairs (but NOTE: effect sizes are negligible):')
    for _, r in sig_fish.iterrows():
        diff_pp = abs(r['Difference']) * 100
        better = r['Channel A'] if r['Rate A'] > r['Rate B'] else r['Channel B']
        print(f'    {r["Channel A"]:12s} vs {r["Channel B"]:12s} | '
              f'Δ={diff_pp:.4f}pp | OR={r["Odds Ratio"]:.4f} | adj-p={r["p_value_fdr"]:.2e}')
    print(f'\n  ⚠ Max absolute difference: {sig_fish["Difference"].abs().max()*100:.4f} pp')
    print(f'  These are statistically significant due to very large n (~33K/channel),')
    print(f'  but practically negligible (< 0.06 percentage points).')

# ─────────────────────────────────────────────────────────────────────────────
# 2. BOOTSTRAP CONFIDENCE INTERVALS FOR CPA AND ROAS
# ─────────────────────────────────────────────────────────────────────────────
def bootstrap_ci(data, n_bootstrap=1000, ci_level=0.95):
    means = [np.mean(np.random.choice(data, len(data), replace=True)) for _ in range(n_bootstrap)]
    lo = np.percentile(means, (1 - ci_level) / 2 * 100)
    hi = np.percentile(means, (1 + ci_level) / 2 * 100)
    return lo, hi

ci_records = []
for ch in channels:
    cpa_vals  = df[df['Channel'] == ch]['CPA'].dropna().values
    roas_vals = df[df['Channel'] == ch]['ROAS'].dropna().values
    cpa_lo, cpa_hi   = bootstrap_ci(cpa_vals)
    roas_lo, roas_hi = bootstrap_ci(roas_vals)
    ci_records.append({
        'Channel':          ch,
        'Mean CPA ($)':     round(cpa_vals.mean(), 2),
        'CPA 95% CI':       f'[{cpa_lo:.1f}, {cpa_hi:.1f}]',
        'Mean ROAS':        round(roas_vals.mean(), 4),
        'ROAS 95% CI':      f'[{roas_lo:.4f}, {roas_hi:.4f}]',
        'Mean Conv Rate':   round(df[df['Channel']==ch]['Conv_Rate'].mean(), 6),
    })

ci_df = pd.DataFrame(ci_records).sort_values('Mean CPA ($)')
print('\n' + '=' * 65)
print('95% BOOTSTRAP CONFIDENCE INTERVALS')
print('=' * 65)
print(ci_df.to_string(index=False))

# CI overlap chart
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, metric, col_mean, col_lo, col_hi, xlabel in [
    (axes[0], 'CPA ($)',  'Mean CPA ($)', None, None, 'CPA ($)'),
    (axes[1], 'ROAS',     'Mean ROAS',    None, None, 'ROAS'),
]:
    ch_list = ci_df['Channel'].tolist()
    means = ci_df[col_mean].values
    # re-compute CIs from data for plotting
    lo_vals, hi_vals = [], []
    for ch in ch_list:
        vals = df[df['Channel']==ch][('CPA' if 'CPA' in col_mean else 'ROAS')].values
        lo, hi = bootstrap_ci(vals, n_bootstrap=200)
        lo_vals.append(lo)
        hi_vals.append(hi)

    y_pos = range(len(ch_list))
    ax.barh(y_pos, means, height=0.4, color='#3498DB', alpha=0.6)
    for i, (lo, hi, m) in enumerate(zip(lo_vals, hi_vals, means)):
        ax.plot([lo, hi], [i, i], 'k-', linewidth=2)
        ax.plot([lo, hi], [i, i], 'k|', markersize=8)
        ax.text(hi + (hi - lo)*0.05, i, f'{m:,.2f}', va='center', fontsize=8)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(ch_list, fontsize=9)
    ax.set_xlabel(xlabel)
    ax.set_title(f'{xlabel} with 95% Bootstrap CI', fontweight='bold')
    ax.spines[['top', 'right']].set_visible(False)

plt.suptitle('Channel Metrics: Confidence Intervals Overlap Heavily\n→ No Meaningful Difference Between Channels',
             fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'cpa_confidence_intervals.png', dpi=150, bbox_inches='tight')
plt.close()
print('✓ Saved: cpa_confidence_intervals.png')

# ─────────────────────────────────────────────────────────────────────────────
# 3. COMPOSITE RANKING & BUDGET ALLOCATION
# ─────────────────────────────────────────────────────────────────────────────
# Since channel differences are negligible on CPA/ROAS, we rank on:
# Engagement Score (proxy for brand value), Conv_Rate, ROAS
agg_ch = agg.copy().sort_values('Channel')

def rank_score(series, higher_better=True):
    norm = (series - series.min()) / (series.max() - series.min() + 1e-9)
    return norm * 100 if higher_better else (1 - norm) * 100

agg_ch['score_ROAS']    = rank_score(agg_ch['ROAS_mean'],  higher_better=True)
agg_ch['score_CR']      = rank_score(agg_ch['Conv_Rate'],  higher_better=True)
agg_ch['score_CPA']     = rank_score(agg_ch['CPA_mean'],   higher_better=False)
agg_ch['score_Eng']     = rank_score(agg_ch['Eng_Score'],  higher_better=True)
agg_ch['composite']     = (agg_ch['score_ROAS'] * 0.35 +
                            agg_ch['score_CR']   * 0.35 +
                            agg_ch['score_CPA']  * 0.15 +
                            agg_ch['score_Eng']  * 0.15)
agg_ch = agg_ch.sort_values('composite', ascending=False).reset_index(drop=True)

BUDGET = 500_000
total_score = agg_ch['composite'].sum()
agg_ch['budget_pct'] = agg_ch['composite'] / total_score * 100
agg_ch['budget_$']   = (agg_ch['budget_pct'] / 100 * BUDGET).round(0).astype(int)
# Constraints: min $60K, max $120K (channels are similar → near-equal split is appropriate)
agg_ch['budget_$'] = agg_ch['budget_$'].clip(lower=60000, upper=120000)
agg_ch['budget_$'] = (agg_ch['budget_$'] / agg_ch['budget_$'].sum() * BUDGET).round(0).astype(int)

print('\n' + '=' * 65)
print('COMPOSITE SCORE & BUDGET ALLOCATION ($500K)')
print('=' * 65)
display = agg_ch[['Channel', 'ROAS_mean', 'Conv_Rate', 'CPA_mean', 'Eng_Score', 'composite', 'budget_$']]
print(display.round(4).to_string(index=False))

# Budget pie chart
fig, ax = plt.subplots(figsize=(8, 6))
colors_pie = ['#2ECC71', '#3498DB', '#9B59B6', '#F39C12', '#E74C3C', '#1ABC9C']
wedges, texts, autotexts = ax.pie(
    agg_ch['budget_$'], labels=agg_ch['Channel'],
    autopct=lambda p: f'${p/100*BUDGET:,.0f}\n({p:.1f}%)',
    startangle=140, colors=colors_pie, pctdistance=0.75)
for at in autotexts:
    at.set_fontsize(8)
ax.set_title('Recommended $500K Monthly Budget Allocation\n'
             '(channels perform similarly → near-equal split justified)',
             fontweight='bold')
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'budget_allocation.png', dpi=150, bbox_inches='tight')
plt.close()
print('✓ Saved: budget_allocation.png')

# ─────────────────────────────────────────────────────────────────────────────
# 4. EXECUTIVE MEMO
# ─────────────────────────────────────────────────────────────────────────────
today       = date.today().strftime('%B %d, %Y')
best_ch     = agg_ch.iloc[0]['Channel']
worst_ch    = agg_ch.iloc[-1]['Channel']
avg_cpa     = df['CPA'].mean()
avg_roas    = df['ROAS'].mean()
max_cr_ch   = agg_ch.sort_values('Conv_Rate', ascending=False).iloc[0]['Channel']
max_cr_val  = agg_ch.sort_values('Conv_Rate', ascending=False).iloc[0]['Conv_Rate']

memo = f"""# EXECUTIVE MEMO
## Marketing Channel ROI Analysis — Budget Allocation Recommendation

| | |
|---|---|
| **Date** | {today} |
| **To** | Chief Marketing Officer |
| **From** | Marketing Analytics Team |
| **Dataset** | Kaggle — Marketing Campaign Performance Dataset |
| **Source** | https://www.kaggle.com/datasets/manishabhatt22/marketing-campaign-performance-dataset |
| **Period** | January 1, 2021 – December 31, 2021 |
| **Sample** | 200,000 campaigns across 6 channels (~33,400/channel) |

---

## Executive Summary

This memo presents a statistically rigorous analysis of 6 marketing channels over a full year
(200,000 campaigns). Using Welch's t-tests, Fisher's exact tests, and FDR
(Benjamini-Hochberg) multiple comparisons correction, we find that **channels perform
remarkably similarly** across all key metrics. While some conversion rate differences
survive statistical correction, the effect sizes are negligibly small (< 0.06 percentage points).
The key business implication is that **the current channel mix is well-balanced** and drastic
reallocation is not statistically justified.

---

## Key Findings

### Performance Overview

Across all 6 channels (Email, Facebook, Google Ads, Instagram, Website, YouTube), the average
metrics are strikingly uniform: average CPA is approximately ${avg_cpa:,.0f}, average ROAS is
{avg_roas:.2f}x, and conversion rates cluster tightly around 8.0%. The top-scoring channel
by composite ranking is **{best_ch}**; the lowest is **{worst_ch}**, though the gap is minimal.

### Statistical Test Results

**CPA Comparisons (Welch's t-test, 15 pairs):**
All 15 pairwise CPA comparisons are NOT statistically significant. Every Cohen's d is below
0.02 (negligible). This means we cannot reject the null hypothesis that any two channels have
different CPA. There is no statistical basis for shifting budget based on CPA differences alone.

**Conversion Rate Comparisons (Fisher's Exact Test, 15 pairs):**
9 out of 15 pairs show statistically significant conversion rate differences, and all 9 survive
FDR correction. However, the practical effect is negligible: the largest difference is only
0.056 percentage points (e.g., 8.032% vs. 7.976%), corresponding to roughly 9 extra conversions
per 18 million clicks. Odds ratios range from 0.995 to 1.008 — essentially 1.0.

### Why Significant But Not Meaningful?

This is a classic illustration of **statistical power overwhelming practical significance**.
With ~33,000 campaigns per channel, our tests can detect differences as small as 0.001
percentage points. The p-values reach 4×10⁻¹⁰ for differences that are operationally
indistinguishable. Bonferroni and FDR corrections reduce false discoveries, but they cannot
correct for the fundamental issue that statistical significance ≠ practical significance
when sample sizes are extremely large.

### Data Adequacy (Power Analysis)

With 33,000+ campaigns per channel, we have essentially **infinite statistical power**:
- 5% CPA difference detectable with 80% power at n = 1,000 campaigns
- 10% CPA difference detectable with 80% power at n = 500 campaigns
- Current data (33K/channel) provides >99.9% power for any effect ≥ 1%
- Conclusion: data is more than adequate; the absence of CPA significance reflects
  genuine channel equivalence, not insufficient data.

---

## Recommendations

### Budget Allocation ($500,000/month)

Given the statistical equivalence of channels, we recommend a **near-equal distribution**
with modest tilts toward channels with marginally higher composite scores:

| Channel | Recommended Budget | % of Total |
|---|---|---|
| {agg_ch.iloc[0]["Channel"]} | ${agg_ch.iloc[0]["budget_$"]:,} | {agg_ch.iloc[0]["budget_$"]/BUDGET*100:.1f}% |
| {agg_ch.iloc[1]["Channel"]} | ${agg_ch.iloc[1]["budget_$"]:,} | {agg_ch.iloc[1]["budget_$"]/BUDGET*100:.1f}% |
| {agg_ch.iloc[2]["Channel"]} | ${agg_ch.iloc[2]["budget_$"]:,} | {agg_ch.iloc[2]["budget_$"]/BUDGET*100:.1f}% |
| {agg_ch.iloc[3]["Channel"]} | ${agg_ch.iloc[3]["budget_$"]:,} | {agg_ch.iloc[3]["budget_$"]/BUDGET*100:.1f}% |
| {agg_ch.iloc[4]["Channel"]} | ${agg_ch.iloc[4]["budget_$"]:,} | {agg_ch.iloc[4]["budget_$"]/BUDGET*100:.1f}% |
| {agg_ch.iloc[5]["Channel"]} | ${agg_ch.iloc[5]["budget_$"]:,} | {agg_ch.iloc[5]["budget_$"]/BUDGET*100:.1f}% |

### Strategic Actions

1. **Do not make large budget reallocations based on this data alone.** No channel
   demonstrates a practically meaningful performance advantage over any other.

2. **Investigate CPA drivers within channels** rather than across channels. Segment by
   Campaign_Type, Target_Audience, and Customer_Segment — these within-channel dimensions
   may reveal genuine performance differences worth optimising.

3. **Run controlled A/B experiments** with pre-specified Minimum Detectable Effects (MDE).
   Define what CPA difference is *actionable* (e.g., ≥10%) before running a test, and
   size samples accordingly (~500 campaigns needed for 80% power at 10% MDE).

4. **Monitor Engagement Score** as a leading indicator. While CPA differences are absent,
   engagement differences may predict future performance divergence.

5. **Audit data collection methodology.** The extreme uniformity of metrics across channels
   may reflect how campaigns are designed and distributed across channels — not necessarily
   that all channels are identical in the market.

---

## Statistical Caveats

- **Dataset characteristics:** The dataset shows unusually uniform distributions across channels,
  which may reflect the data generation process or deliberate campaign balancing. Results should
  be interpreted with this in mind.
- **Multiple comparisons:** 30 total hypothesis tests. Both Bonferroni and FDR corrections
  applied. All CPA tests fail to reach significance; 9/15 conversion rate tests survive FDR.
- **Statistical vs. practical significance:** The 9 significant conversion rate differences
  have odds ratios indistinguishable from 1.0 in practice. Cohen's d for all CPA comparisons
  is < 0.02 (negligible by any standard classification).
- **Confidence intervals overlap completely:** 95% bootstrap CIs for CPA and ROAS across
  all 6 channels overlap substantially, confirming channel equivalence.
- **Attribution not modeled:** Cross-channel attribution effects are not captured.
- **Power is not a limitation here:** With 33K+ campaigns per channel, insufficient power
  cannot explain the absence of significant CPA differences.

---

## Next Steps

1. Segment analysis by Campaign_Type, Target_Audience, and Customer_Segment within each channel
2. Define actionable Minimum Detectable Effects before future A/B tests
3. Investigate engagement score trends as potential leading performance indicator
4. Consult with channel managers on qualitative differences (audience quality, brand safety, etc.)
5. Revisit with attribution-weighted data if available

---
*Analysis conducted using Python (pandas, scipy, numpy, matplotlib). Dataset:
Kaggle — Marketing Campaign Performance Dataset (200K campaigns, 2021).*
"""

with open(OUTPUT_DIR + 'executive_memo.md', 'w') as f:
    f.write(memo)
print('\n✓ Saved: executive_memo.md')
print('\nPart 5 COMPLETE')
