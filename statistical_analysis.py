from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind, fisher_exact, false_discovery_control
from itertools import combinations
 
np.random.seed(42)
OUTPUT_DIR = "/Users/user/Desktop/Ironhack/Week7/LAB | Statistical Analysis/"
 
df  = pd.read_csv(OUTPUT_DIR + 'marketing_data.csv', parse_dates=['Date'])
agg = pd.read_csv(OUTPUT_DIR + 'channel_summary.csv')
channels = sorted(df['Channel'].unique().tolist())
 
# ─────────────────────────────────────────────────────────────────────────────
# PART 2A: WELCH'S t-TEST ON CPA (per-campaign level)
# ─────────────────────────────────────────────────────────────────────────────
print('=' * 65)
print('PART 2A: PAIRWISE t-TESTS ON CPA')
print('=' * 65)
print(f'n per channel: ~{len(df)//len(channels):,} campaigns each\n')
 
cpa_results = []
for ch_a, ch_b in combinations(channels, 2):
    a = df[df['Channel'] == ch_a]['CPA'].dropna().values
    b = df[df['Channel'] == ch_b]['CPA'].dropna().values
 
    t_stat, p_val = ttest_ind(a, b, equal_var=False)
    mean_a, mean_b = a.mean(), b.mean()
    diff    = mean_b - mean_a
    pct_diff = (diff / mean_a) * 100
 
    pooled_std = np.sqrt((np.var(a, ddof=1) + np.var(b, ddof=1)) / 2)
    cohens_d   = diff / pooled_std if pooled_std > 0 else 0
 
    if   abs(cohens_d) < 0.2:  effect = 'negligible'
    elif abs(cohens_d) < 0.5:  effect = 'small'
    elif abs(cohens_d) < 0.8:  effect = 'medium'
    else:                       effect = 'large'
 
    cpa_results.append({
        'Channel A':              ch_a,
        'Channel B':              ch_b,
        'Mean CPA A':             round(mean_a, 2),
        'Mean CPA B':             round(mean_b, 2),
        'Difference':             round(diff, 2),
        '% Difference':           round(pct_diff, 3),
        't-stat':                 round(t_stat, 4),
        'p-value':                p_val,
        "Cohen's d":              round(cohens_d, 4),
        'Effect Size':            effect,
        'Significant (α=0.05)':   p_val < 0.05,
    })
    sig = '✓' if p_val < 0.05 else ' '
    print(f'  {sig} {ch_a:12s} vs {ch_b:12s} | Δ=${diff:+.1f} ({pct_diff:+.2f}%) '
          f'| p={p_val:.4f} | d={cohens_d:.4f} ({effect})')
 
cpa_df = pd.DataFrame(cpa_results)
print(f'\nTotal CPA comparisons: {len(cpa_df)} | Significant (α=0.05): {cpa_df["Significant (α=0.05)"].sum()}')
 
# ─────────────────────────────────────────────────────────────────────────────
# PART 2A-bis: WELCH'S t-TEST ON ROAS (per-campaign level)
# ─────────────────────────────────────────────────────────────────────────────
print('\n' + '=' * 65)
print('PART 2A-bis: PAIRWISE t-TESTS ON ROAS')
print('=' * 65)
 
roas_results = []
for ch_a, ch_b in combinations(channels, 2):
    a = df[df['Channel'] == ch_a]['ROAS'].dropna().values
    b = df[df['Channel'] == ch_b]['ROAS'].dropna().values
 
    t_stat, p_val = ttest_ind(a, b, equal_var=False)
    mean_a, mean_b = a.mean(), b.mean()
    diff     = mean_b - mean_a
    pct_diff = (diff / mean_a) * 100
 
    pooled_std = np.sqrt((np.var(a, ddof=1) + np.var(b, ddof=1)) / 2)
    cohens_d   = diff / pooled_std if pooled_std > 0 else 0
 
    if   abs(cohens_d) < 0.2:  effect = 'negligible'
    elif abs(cohens_d) < 0.5:  effect = 'small'
    elif abs(cohens_d) < 0.8:  effect = 'medium'
    else:                       effect = 'large'
 
    roas_results.append({
        'Channel A':            ch_a,
        'Channel B':            ch_b,
        'Mean ROAS A':          round(mean_a, 4),
        'Mean ROAS B':          round(mean_b, 4),
        'Difference':           round(diff, 4),
        '% Difference':         round(pct_diff, 3),
        't-stat':               round(t_stat, 4),
        'p-value':              p_val,
        "Cohen's d":            round(cohens_d, 4),
        'Effect Size':          effect,
        'Significant (α=0.05)': p_val < 0.05,
    })
    sig = '✓' if p_val < 0.05 else ' '
    print(f'  {sig} {ch_a:12s} vs {ch_b:12s} | Δ={diff:+.4f} ({pct_diff:+.2f}%) '
          f'| p={p_val:.4f} | d={cohens_d:.4f} ({effect})')
 
roas_df = pd.DataFrame(roas_results)
print(f'\nTotal ROAS comparisons: {len(roas_df)} | Significant (α=0.05): {roas_df["Significant (α=0.05)"].sum()}')
 
# ── ROAS HEATMAP
n = len(channels)
mask = np.eye(n, dtype=bool)
roas_pval_matrix = pd.DataFrame(np.ones((n, n)), index=channels, columns=channels)
for _, row in roas_df.iterrows():
    roas_pval_matrix.loc[row['Channel A'], row['Channel B']] = row['p-value']
    roas_pval_matrix.loc[row['Channel B'], row['Channel A']] = row['p-value']
 
fig, ax = plt.subplots(figsize=(9, 7))
sns.heatmap(roas_pval_matrix, annot=True, fmt='.4f', cmap='RdYlGn_r',
            vmin=0, vmax=0.1, linewidths=0.5, linecolor='white',
            mask=mask, ax=ax, cbar_kws={'label': 'p-value'})
ax.set_title('ROAS Pairwise t-Test p-values\n(red = significant at α=0.05)', fontweight='bold')
plt.xticks(rotation=45, ha='right', fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'roas_comparison_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print('✓ Saved: roas_comparison_heatmap.png')
 
# ── CPA HEATMAP
n = len(channels)
pval_matrix = pd.DataFrame(np.ones((n, n)), index=channels, columns=channels)
for _, row in cpa_df.iterrows():
    pval_matrix.loc[row['Channel A'], row['Channel B']] = row['p-value']
    pval_matrix.loc[row['Channel B'], row['Channel A']] = row['p-value']
 
fig, ax = plt.subplots(figsize=(9, 7))
mask = np.eye(n, dtype=bool)
sns.heatmap(pval_matrix, annot=True, fmt='.4f', cmap='RdYlGn_r',
            vmin=0, vmax=0.1, linewidths=0.5, linecolor='white',
            mask=mask, ax=ax, cbar_kws={'label': 'p-value'})
ax.set_title('CPA Pairwise t-Test p-values\n(red = significant at α=0.05)', fontweight='bold')
plt.xticks(rotation=45, ha='right', fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'cpa_comparison_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print('✓ Saved: cpa_comparison_heatmap.png')
 
# ─────────────────────────────────────────────────────────────────────────────
# PART 2B: FISHER'S EXACT TEST ON CONVERSION RATES
# Aggregate: total Conversions and total Clicks per channel
# ─────────────────────────────────────────────────────────────────────────────
print('\n' + '=' * 65)
print('PART 2B: PAIRWISE FISHER\'S EXACT TEST ON CONVERSION RATES')
print('=' * 65)
 
conv_agg = df.groupby('Channel').agg(
    total_conversions = ('Conversions', 'sum'),
    total_clicks      = ('Clicks',      'sum'),
).reset_index()
conv_agg['non_conversions']  = conv_agg['total_clicks'] - conv_agg['total_conversions']
conv_agg['conversion_rate']  = conv_agg['total_conversions'] / conv_agg['total_clicks']
 
print('\nAggregated conversion data per channel:')
print(conv_agg[['Channel','total_conversions','total_clicks','conversion_rate']].round(6).to_string(index=False))
 
fisher_results = []
for ch_a, ch_b in combinations(channels, 2):
    ra = conv_agg[conv_agg['Channel'] == ch_a].iloc[0]
    rb = conv_agg[conv_agg['Channel'] == ch_b].iloc[0]
 
    contingency = [
        [ra['total_conversions'], ra['non_conversions']],
        [rb['total_conversions'], rb['non_conversions']],
    ]
    odds_ratio, p_val = fisher_exact(contingency, alternative='two-sided')
    rate_a, rate_b = ra['conversion_rate'], rb['conversion_rate']
    diff    = rate_b - rate_a
    pct_diff = (diff / rate_a) * 100
 
    fisher_results.append({
        'Channel A':            ch_a,
        'Channel B':            ch_b,
        'Rate A':               round(rate_a, 6),
        'Rate B':               round(rate_b, 6),
        'Difference':           round(diff, 6),
        '% Difference':         round(pct_diff, 3),
        'Odds Ratio':           round(odds_ratio, 6),
        'p-value':              p_val,
        'Significant (α=0.05)': p_val < 0.05,
    })
    sig = '✓' if p_val < 0.05 else ' '
    print(f'  {sig} {ch_a:12s} vs {ch_b:12s} | OR={odds_ratio:.4f} | p={p_val:.4e} | Δ={diff*100:+.4f}pp')
 
fisher_df = pd.DataFrame(fisher_results)
print(f'\nTotal Fisher comparisons: {len(fisher_df)} | Significant (α=0.05): {fisher_df["Significant (α=0.05)"].sum()}')
 
# Conversion rate bar chart
fig, ax = plt.subplots(figsize=(9, 5))
conv_sorted = conv_agg.sort_values('conversion_rate', ascending=True)
cmap_vals = (conv_sorted['conversion_rate'] - conv_sorted['conversion_rate'].min()) / \
            (conv_sorted['conversion_rate'].max() - conv_sorted['conversion_rate'].min() + 1e-9)
colors = [plt.cm.RdYlGn(v) for v in cmap_vals]
bars = ax.barh(conv_sorted['Channel'], conv_sorted['conversion_rate'] * 100,
               color=colors, edgecolor='white')
for bar, val in zip(bars, conv_sorted['conversion_rate'] * 100):
    ax.text(bar.get_width() + 0.001, bar.get_y() + bar.get_height() / 2,
            f'{val:.4f}%', va='center', fontsize=9)
ax.set_xlabel('Conversion Rate (%)')
ax.set_title('Conversion Rate by Marketing Channel\n(Kaggle Dataset — 200K campaigns)', fontweight='bold')
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'rate_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print('✓ Saved: rate_comparison.png')
 
# ─────────────────────────────────────────────────────────────────────────────
# PART 3: MULTIPLE COMPARISONS CORRECTION
# ─────────────────────────────────────────────────────────────────────────────
print('\n' + '=' * 65)
print('PART 3: MULTIPLE COMPARISONS CORRECTION')
print('=' * 65)
 
total_tests   = len(cpa_df) + len(roas_df) + len(fisher_df)
expected_fp   = total_tests * 0.05
n_sig_cpa_raw  = int(cpa_df['Significant (α=0.05)'].sum())
n_sig_roas_raw = int(roas_df['Significant (α=0.05)'].sum())
n_sig_fsh_raw  = int(fisher_df['Significant (α=0.05)'].sum())
 
print(f'\nTotal hypothesis tests: {total_tests}')
print(f'  CPA (t-test):             {len(cpa_df)}')
print(f'  ROAS (t-test):            {len(roas_df)}')
print(f'  Conversion rate (Fisher): {len(fisher_df)}')
print(f'Expected false positives at α=0.05 by chance: {expected_fp:.1f}')
print(f'Uncorrected significant — CPA: {n_sig_cpa_raw} | ROAS: {n_sig_roas_raw} | Conv Rate: {n_sig_fsh_raw}')
 
# ── Bonferroni
alpha = 0.05
alpha_bonf_cpa  = alpha / len(cpa_df)
alpha_bonf_roas = alpha / len(roas_df)
alpha_bonf_fsh  = alpha / len(fisher_df)
cpa_df['significant_bonferroni']   = cpa_df['p-value']   < alpha_bonf_cpa
roas_df['significant_bonferroni']  = roas_df['p-value']  < alpha_bonf_roas
fisher_df['significant_bonferroni']= fisher_df['p-value']< alpha_bonf_fsh
n_bonf_cpa  = int(cpa_df['significant_bonferroni'].sum())
n_bonf_roas = int(roas_df['significant_bonferroni'].sum())
n_bonf_fsh  = int(fisher_df['significant_bonferroni'].sum())
 
print(f'\nBonferroni α (CPA): {alpha_bonf_cpa:.5f} | α (ROAS): {alpha_bonf_roas:.5f} | α (Fisher): {alpha_bonf_fsh:.5f}')
print(f'Significant after Bonferroni — CPA: {n_bonf_cpa} | ROAS: {n_bonf_roas} | Conv Rate: {n_bonf_fsh}')
 
# ── FDR (Benjamini-Hochberg)
cpa_df['p_value_fdr']         = false_discovery_control(cpa_df['p-value'].values,    method='bh')
roas_df['p_value_fdr']        = false_discovery_control(roas_df['p-value'].values,   method='bh')
fisher_df['p_value_fdr']      = false_discovery_control(fisher_df['p-value'].values, method='bh')
cpa_df['significant_fdr']     = cpa_df['p_value_fdr']    < alpha
roas_df['significant_fdr']    = roas_df['p_value_fdr']   < alpha
fisher_df['significant_fdr']  = fisher_df['p_value_fdr'] < alpha
n_fdr_cpa  = int(cpa_df['significant_fdr'].sum())
n_fdr_roas = int(roas_df['significant_fdr'].sum())
n_fdr_fsh  = int(fisher_df['significant_fdr'].sum())
 
print(f'Significant after FDR (BH) — CPA: {n_fdr_cpa} | ROAS: {n_fdr_roas} | Conv Rate: {n_fdr_fsh}')
 
# Print FDR-significant pairs
if n_fdr_cpa > 0:
    print('\n  CPA pairs surviving FDR correction:')
    cols = ['Channel A','Channel B','Mean CPA A','Mean CPA B','% Difference',"Cohen's d",'Effect Size','p_value_fdr']
    print(cpa_df[cpa_df['significant_fdr']][cols].round(4).to_string(index=False))
else:
    print('\n  No CPA pairs survive FDR correction.')
 
if n_fdr_fsh > 0:
    print('\n  Conversion rate pairs surviving FDR correction:')
    cols = ['Channel A','Channel B','Rate A','Rate B','Difference','Odds Ratio','p_value_fdr']
    print(fisher_df[fisher_df['significant_fdr']][cols].round(6).to_string(index=False))
else:
    print('\n  No conversion rate pairs survive FDR correction.')
 
# ── Summary table + chart
correction_summary = pd.DataFrame({
    'Method':                ['Uncorrected (α=0.05)', 'Bonferroni', 'FDR (BH)'],
    'CPA Significant':       [n_sig_cpa_raw,  n_bonf_cpa,  n_fdr_cpa],
    'ROAS Significant':      [n_sig_roas_raw, n_bonf_roas, n_fdr_roas],
    'Conv.Rate Significant': [n_sig_fsh_raw,  n_bonf_fsh,  n_fdr_fsh],
})
correction_summary['Total'] = (correction_summary['CPA Significant'] +
                                correction_summary['ROAS Significant'] +
                                correction_summary['Conv.Rate Significant'])
print('\nCorrection comparison:')
print(correction_summary.to_string(index=False))
 
fig, ax = plt.subplots(figsize=(9, 5))
x = np.arange(len(correction_summary))
w = 0.28
for offset, col, color, label in [(-w, 'CPA Significant', '#E74C3C', 'CPA'),
                                    (0,  'ROAS Significant', '#9B59B6', 'ROAS'),
                                    (w,  'Conv.Rate Significant', '#3498DB', 'Conv. Rate')]:
    bars = ax.bar(x + offset, correction_summary[col], w, label=label, color=color, alpha=0.85)
    for bar in bars:
        if bar.get_height() > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                    str(int(bar.get_height())), ha='center', fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(correction_summary['Method'], fontsize=10)
ax.set_ylabel('Number of Significant Comparisons')
ax.set_title('Effect of Multiple Comparisons Correction\n(Kaggle Dataset — 200K campaigns)',
             fontweight='bold')
ax.legend()
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'correction_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print('✓ Saved: correction_comparison.png')
 
# Save
cpa_df.to_csv(OUTPUT_DIR + 'cpa_ttest_results.csv', index=False)
roas_df.to_csv(OUTPUT_DIR + 'roas_ttest_results.csv', index=False)
fisher_df.to_csv(OUTPUT_DIR + 'fisher_results.csv', index=False)
print('✓ Saved: cpa_ttest_results.csv, roas_ttest_results.csv, fisher_results.csv')
print('\nParts 2 & 3 COMPLETE')
 