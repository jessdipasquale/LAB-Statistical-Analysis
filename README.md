# Lab | Statistical Analysis

## Key Findings

1. **Uniform CPA**: no significant differences across channels (all Cohen's d < 0.02)
2. **Near-identical conversion rate**: 9/15 pairs significant after FDR, but differences < 0.06pp — practically negligible
3. **Very high statistical power**: with 33K campaigns/channel, any difference ≥ 1% would be detected
4. **Conclusion**: channels perform equivalently — a large budget reallocation is not statistically justified

---

## How to Run
```bash
pip install numpy pandas matplotlib seaborn scipy

python data_exploration.py
python statistical_analysis.py
python power_analysis.py
python business_recommendations.py
```

---

## Output Files

| File | Content |
|---|---|
| `marketing_data.csv` | Cleaned dataset (200K rows) |
| `channel_summary.csv` | Aggregated metrics per channel |
| `cpa_ttest_results.csv` | t-test results + corrections |
| `fisher_results.csv` | Fisher's exact test results + corrections |
| `power_analysis_results.csv` | Statistical power grid |
| `executive_memo.md` | Executive memo for the CMO |
| `group_metrics_overview.png` | Bar charts of key metrics by channel |
| `group_distributions.png` | CPA/ROAS/CR distributions |
| `cpa_comparison_heatmap.png` | p-value heatmap (CPA) |
| `rate_comparison.png` | Conversion rate by channel |
| `correction_comparison.png` | Effect of multiple comparisons corrections |
| `power_analysis_cpa.png` | Power curves |
| `cpa_confidence_intervals.png` | Bootstrap CIs for CPA and ROAS |
| `budget_allocation.png` | Recommended budget allocation |