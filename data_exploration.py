import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

np.random.seed(42)
RAW_PATH   = "/Users/user/Desktop/Ironhack/Week7/LAB | Statistical Analysis/marketing_campaign_dataset.csv"
OUTPUT_DIR = "/Users/user/Desktop/Ironhack/Week7/LAB | Statistical Analysis/"

# ─────────────────────────────────────────────────────────────────────────────
# 1. LOAD & INSPECT RAW DATA
# ─────────────────────────────────────────────────────────────────────────────
df_raw = pd.read_csv(RAW_PATH)

print("=" * 65)
print("DATASET OVERVIEW — RAW")
print("=" * 65)
print(f"Shape:   {df_raw.shape[0]:,} rows × {df_raw.shape[1]} columns")
print(f"Columns: {df_raw.columns.tolist()}")
print(f"\nFirst 3 rows:\n{df_raw.head(3).to_string()}")
print(f"\nData types:\n{df_raw.dtypes.to_string()}")
print(f"\nMissing values:\n{df_raw.isnull().sum().to_string()}")

print(f"\nGrouping variable — Channel_Used ({df_raw['Channel_Used'].nunique()} channels):")
print(df_raw['Channel_Used'].value_counts().to_string())

# ─────────────────────────────────────────────────────────────────────────────
# 2. CLEAN DATA
# ─────────────────────────────────────────────────────────────────────────────
df = df_raw.copy()

# Fix Acquisition_Cost: remove "$" and "," then cast to float
df['Acquisition_Cost'] = (
    df['Acquisition_Cost']
    .astype(str)
    .str.replace('$', '', regex=False)
    .str.replace(',', '', regex=False)
    .astype(float)
)

# Parse date
df['Date'] = pd.to_datetime(df['Date'])

# Derive Conversions from Conversion_Rate × Clicks (rounded to integer)
df['Conversions'] = (df['Conversion_Rate'] * df['Clicks']).round().astype(int)

# Non-conversions for Fisher's test later
df['Non_Conversions'] = df['Clicks'] - df['Conversions']

# CTR
df['CTR'] = df['Clicks'] / df['Impressions']

# Rename columns for clarity
df.rename(columns={
    'Acquisition_Cost': 'CPA',
    'ROI':              'ROAS',
    'Conversion_Rate':  'Conv_Rate',
    'Channel_Used':     'Channel',
}, inplace=True)

print("\n" + "=" * 65)
print("DATASET OVERVIEW — CLEANED")
print("=" * 65)
print(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"Date range: {df['Date'].min().date()} → {df['Date'].max().date()}")
print(f"Channels: {sorted(df['Channel'].unique().tolist())}")
print(f"\nMissing values after cleaning:\n{df.isnull().sum().to_string()}")

# ─────────────────────────────────────────────────────────────────────────────
# 3. AGGREGATE METRICS PER CHANNEL
# ─────────────────────────────────────────────────────────────────────────────
agg = df.groupby('Channel').agg(
    N_campaigns  = ('Campaign_ID',  'count'),
    Impressions  = ('Impressions',  'sum'),
    Clicks       = ('Clicks',       'sum'),
    Conversions  = ('Conversions',  'sum'),
    CPA_mean     = ('CPA',          'mean'),
    ROAS_mean    = ('ROAS',         'mean'),
    Conv_Rate    = ('Conv_Rate',    'mean'),
    CTR          = ('CTR',          'mean'),
    Eng_Score    = ('Engagement_Score', 'mean'),
).reset_index()

agg['CTR_agg']   = agg['Clicks']       / agg['Impressions']
agg['CR_agg']    = agg['Conversions']  / agg['Clicks']

print("\n" + "=" * 65)
print("CHANNEL METRICS SUMMARY")
print("=" * 65)
display_cols = ['Channel','N_campaigns','CPA_mean','ROAS_mean','Conv_Rate','CTR_agg','CR_agg','Eng_Score']
print(agg[display_cols].round(4).sort_values('ROAS_mean', ascending=False).to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# 4. VISUALISE KEY METRICS
# ─────────────────────────────────────────────────────────────────────────────
metrics_to_plot = {
    'Avg CPA ($)':          ('CPA_mean',   False),
    'Avg ROAS':             ('ROAS_mean',  True),
    'Avg Conversion Rate':  ('Conv_Rate',  True),
    'Total Conversions':    ('Conversions', True),
    'Avg CTR':              ('CTR_agg',    True),
    'Avg Engagement Score': ('Eng_Score',  True),
}

fig, axes = plt.subplots(2, 3, figsize=(18, 11))
axes = axes.flatten()
cmap = plt.cm.RdYlGn

for idx, (title, (col, higher_better)) in enumerate(metrics_to_plot.items()):
    ax = axes[idx]
    plot_df = agg[['Channel', col]].sort_values(col, ascending=True)
    vals = plot_df[col].values
    norm = (vals - vals.min()) / (vals.max() - vals.min() + 1e-9)
    bar_colors = [cmap(n if higher_better else 1 - n) for n in norm]
    bars = ax.barh(plot_df['Channel'], plot_df[col], color=bar_colors, edgecolor='white')
    for bar, val in zip(bars, plot_df[col]):
        ax.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height() / 2,
                f'{val:,.4f}' if val < 1 else f'{val:,.2f}',
                va='center', fontsize=8)
    ax.set_title(title, fontweight='bold', fontsize=11)
    ax.spines[['top', 'right']].set_visible(False)

plt.suptitle('Marketing Channel Performance Overview\n(Kaggle — Marketing Campaign Performance Dataset)',
             fontsize=14, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'group_metrics_overview.png', dpi=150, bbox_inches='tight')
plt.close()
print('\n✓ Saved: group_metrics_overview.png')

# ─────────────────────────────────────────────────────────────────────────────
# 5. DISTRIBUTION PLOTS (per-campaign CPA, ROAS, Conv_Rate)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
palette = sns.color_palette('tab10', n_colors=df['Channel'].nunique())
ch_colors = dict(zip(sorted(df['Channel'].unique()), palette))

for ax, metric, label in zip(axes,
                              ['CPA', 'ROAS', 'Conv_Rate'],
                              ['CPA ($)', 'ROAS', 'Conversion Rate']):
    for ch in sorted(df['Channel'].unique()):
        subset = df[df['Channel'] == ch][metric].dropna()
        subset.plot(kind='hist', bins=30, alpha=0.45, ax=ax,
                    label=ch, color=ch_colors[ch])
    ax.set_xlabel(label)
    ax.set_title(f'{label} Distribution by Channel', fontweight='bold')
    ax.legend(fontsize=7)
    ax.spines[['top', 'right']].set_visible(False)

plt.suptitle('Per-Campaign Metric Distributions by Channel', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'group_distributions.png', dpi=150, bbox_inches='tight')
plt.close()
print('✓ Saved: group_distributions.png')

# ─────────────────────────────────────────────────────────────────────────────
# 6. SAVE CLEANED DATASET
# ─────────────────────────────────────────────────────────────────────────────
df.to_csv(OUTPUT_DIR + 'marketing_data.csv', index=False)
agg.to_csv(OUTPUT_DIR + 'channel_summary.csv', index=False)
print('✓ Saved: marketing_data.csv, channel_summary.csv')

print('\n' + '=' * 65)
print('KEY OBSERVATIONS — PART 1')
print('=' * 65)
best_roas = agg.loc[agg['ROAS_mean'].idxmax(), 'Channel']
best_cr   = agg.loc[agg['Conv_Rate'].idxmax(), 'Channel']
low_cpa   = agg.loc[agg['CPA_mean'].idxmin(),  'Channel']
high_cpa  = agg.loc[agg['CPA_mean'].idxmax(),  'Channel']
print(f'  Best avg ROAS:        {best_roas} ({agg.loc[agg["ROAS_mean"].idxmax(),"ROAS_mean"]:.2f}x)')
print(f'  Best conversion rate: {best_cr}  ({agg.loc[agg["Conv_Rate"].idxmax(),"Conv_Rate"]:.4f})')
print(f'  Lowest avg CPA:       {low_cpa}  (${agg.loc[agg["CPA_mean"].idxmin(),"CPA_mean"]:.2f})')
print(f'  Highest avg CPA:      {high_cpa} (${agg.loc[agg["CPA_mean"].idxmax(),"CPA_mean"]:.2f})')
print(f'\nTotal campaigns analysed: {len(df):,}')
print(f'Period: {df["Date"].min().date()} → {df["Date"].max().date()}')
print('\nPart 1 COMPLETE')
