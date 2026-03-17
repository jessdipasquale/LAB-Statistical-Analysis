#EXECUTIVE MEMO
#Marketing Channel ROI Analysis — Budget Allocation Recommendation

| **Date** | March 17, 2026 |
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
metrics are strikingly uniform: average CPA is approximately $12,504, average ROAS is
5.00x, and conversion rates cluster tightly around 8.0%. The top-scoring channel
by composite ranking is **Website**; the lowest is **Instagram**, though the gap is minimal.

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
| Website | $114,496 | 22.9% |
| Facebook | $106,399 | 21.3% |
| Google Ads | $84,394 | 16.9% |
| Email | $80,214 | 16.0% |
| YouTube | $57,248 | 11.4% |
| Instagram | $57,248 | 11.4% |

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
