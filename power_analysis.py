"""
LAB | Statistical Analysis - Marketing Channel ROI Comparison
Part 4: Power Analysis & Sample Size Planning
Dataset: Kaggle — Marketing Campaign Performance Dataset (200,000 rows)
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import ttest_ind

np.random.seed(42)
OUTPUT_DIR = "/Users/user/Desktop/Ironhack/Week7/LAB | Statistical Analysis/"

df = pd.read_csv(OUTPUT_DIR + 'marketing_data.csv', parse_dates=['Date'])

# Baseline: median CPA across all channels
baseline_cpa = df['CPA'].median()
cpa_std      = df['CPA'].std()
print(f'Baseline CPA: ${baseline_cpa:,.2f}  |  Std: ${cpa_std:,.2f}  |  CV: {cpa_std/baseline_cpa:.2%}')

# ─────────────────────────────────────────────────────────────────────────────
# 1. EMPIRICAL POWER FUNCTION
# ─────────────────────────────────────────────────────────────────────────────
def empirical_power_cpa(true_diff_pct, base_cpa, n_campaigns, n_sim=1000, alpha=0.05):
    """
    Simulate n_sim A/B experiments and return the fraction that reject H0.
    Uses the real CPA std from the dataset (not a fixed 15%).
    """
    std      = df['CPA'].std()
    mean_b   = base_cpa * (1 + true_diff_pct)
    rejections = 0
    for _ in range(n_sim):
        a = np.maximum(np.random.normal(base_cpa, std, n_campaigns), base_cpa * 0.5)
        b = np.maximum(np.random.normal(mean_b,   std, n_campaigns), base_cpa * 0.5)
        _, p = ttest_ind(a, b, equal_var=False)
        if p < alpha:
            rejections += 1
    return rejections / n_sim

# ─────────────────────────────────────────────────────────────────────────────
# 2. POWER GRID
# ─────────────────────────────────────────────────────────────────────────────
effect_sizes  = [0.05, 0.10, 0.15, 0.20]
sample_sizes  = [100, 500, 1000, 5000, 10000, 33000]  # realistic for this dataset

print('\nCalculating power (n_sim=500 per cell)...')
records = []
for eff in effect_sizes:
    for n in sample_sizes:
        pwr = empirical_power_cpa(eff, baseline_cpa, n, n_sim=500)
        records.append({'effect_size_pct': int(eff * 100), 'n_campaigns': n, 'power': round(pwr, 3)})
        print(f'  Effect={int(eff*100):3d}%, n={n:6,} → power={pwr:.3f}')

power_df = pd.DataFrame(records)

# ─────────────────────────────────────────────────────────────────────────────
# 3. POWER CURVE PLOT
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
colors  = ['#E74C3C', '#E67E22', '#3498DB', '#2ECC71']
markers = ['o', 's', '^', 'D']

for eff, color, marker in zip(effect_sizes, colors, markers):
    sub = power_df[power_df['effect_size_pct'] == int(eff * 100)]
    ax.plot(sub['n_campaigns'], sub['power'],
            label=f'{int(eff*100)}% CPA difference',
            color=color, marker=marker, linewidth=2, markersize=7)

ax.axhline(0.80, color='black', linestyle='--', linewidth=1.2, label='80% power target')
ax.axvline(33000, color='grey', linestyle=':', linewidth=1.2, label='Current n/channel (~33K)')
ax.set_xlabel('Number of Campaigns per Channel', fontsize=11)
ax.set_ylabel('Statistical Power', fontsize=11)
ax.set_title('Power Analysis: Detecting CPA Differences\n(Kaggle Dataset — real CPA distribution)',
             fontweight='bold')
ax.legend(loc='lower right', fontsize=9)
ax.set_ylim(0, 1.05)
ax.set_xscale('log')
ax.set_xticks(sample_sizes)
ax.set_xticklabels([f'{n:,}' for n in sample_sizes], rotation=20, fontsize=8)
ax.grid(True, alpha=0.3)
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'power_analysis_cpa.png', dpi=150, bbox_inches='tight')
plt.close()
print('\n✓ Saved: power_analysis_cpa.png')

# ─────────────────────────────────────────────────────────────────────────────
# 4. POWER TABLE
# ─────────────────────────────────────────────────────────────────────────────
pivot = power_df.pivot(index='n_campaigns', columns='effect_size_pct', values='power')
pivot.columns = [f'{c}% diff' for c in pivot.columns]
print('\nPower by Effect Size and Sample Size:')
print(pivot.to_string())

# ─────────────────────────────────────────────────────────────────────────────
# 5. MINIMUM SAMPLE SIZE FOR 80% POWER
# ─────────────────────────────────────────────────────────────────────────────
print('\nMinimum campaigns needed for 80% power:')
print(f'{"Effect":>10}  {"Min n":>10}  {"Status (n=33K)":>18}')
print('-' * 45)
for eff in effect_sizes:
    sub  = power_df[power_df['effect_size_pct'] == int(eff * 100)]
    ok   = sub[sub['power'] >= 0.80]
    min_n = ok['n_campaigns'].min() if not ok.empty else '>33,000'
    status = '✓ Sufficient' if not ok.empty and ok['n_campaigns'].min() <= 33000 else '✗ Need more'
    print(f'{int(eff*100):>9}%  {str(min_n):>10}  {status:>18}')

# ─────────────────────────────────────────────────────────────────────────────
# 6. CURRENT DATA ADEQUACY — FDR-SIGNIFICANT PAIRS
# ─────────────────────────────────────────────────────────────────────────────
fisher_df = pd.read_csv(OUTPUT_DIR + 'fisher_results.csv')
sig_pairs = fisher_df[fisher_df['significant_fdr'] == True]

print(f'\nData adequacy for {len(sig_pairs)} FDR-significant conversion rate pairs:')
print(f'NOTE: Observed differences are ~0.02–0.06 pp — extremely small.')
print(f'With ~33K campaigns per channel, even negligible effects reach significance.\n')

print(f'{"Pair":35s}  {"Δ (pp)":>8}  {"Odds Ratio":>12}  {"Interpretation"}')
print('-' * 80)
for _, r in sig_pairs.iterrows():
    diff_pp = abs(r['Difference']) * 100
    pair    = f'{r["Channel A"]} vs {r["Channel B"]}'
    interp  = 'Statistically significant, practically negligible'
    print(f'{pair:35s}  {diff_pp:>8.4f}  {r["Odds Ratio"]:>12.6f}  {interp}')

print('\n⚠ KEY INSIGHT: Large sample sizes (33K+/channel) grant near-infinite power.')
print('  Differences of 0.05pp in conversion rate ARE detectable but are NOT')
print('  actionable — they correspond to ~9 extra conversions per 18M clicks.')

power_df.to_csv(OUTPUT_DIR + 'power_analysis_results.csv', index=False)
print('\n✓ Saved: power_analysis_results.csv')
print('\nPart 4 COMPLETE')
