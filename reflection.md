# Reflection — Lab: Marketing Channel ROI Comparison

**Dataset:** Kaggle — Marketing Campaign Performance Dataset (200,000 campaigns, 2021)
**Analyst:** Jessica Di Pasquale

---

## 1. What surprised you about the results?

The most surprising finding was how uniform the channel performance turned out to be.
Going into the analysis, the expectation was to find clear winners and losers — a channel
with dramatically lower CPA or higher ROAS. Instead, all 6 channels (Email, Facebook,
Google Ads, Instagram, Website, YouTube) performed within a very narrow band: CPA around
$12,500, ROAS around 5.0x, conversion rate around 8.0%.

The second surprise was the Fisher's exact test results. Nine out of 15 conversion rate
comparisons came back statistically significant — which initially looked like a meaningful
finding. Then looking at the actual numbers, the largest difference was 0.056 percentage
points (8.032% vs 7.976%), with odds ratios essentially equal to 1.0. This was a real-world
demonstration of how statistical significance can be completely decoupled from practical
significance when sample sizes are very large.

A third surprise: the one ROAS comparison that appeared significant before corrections
(Facebook vs Instagram, p=0.027) completely disappeared after both Bonferroni and FDR
correction. It was almost certainly a false positive — exactly the kind of spurious result
that multiple comparisons correction is designed to catch.

---

## 2. How did multiple comparisons correction change your conclusions?

Before correction, the raw results looked like this:
- CPA: 0 significant pairs
- ROAS: 1 significant pair (Facebook vs Instagram)
- Conversion rate: 9 significant pairs

After Bonferroni correction:
- CPA: 0 — unchanged
- ROAS: 0 — the one "significant" result was eliminated (false positive)
- Conversion rate: 7 — two pairs dropped out

After FDR (Benjamini-Hochberg) correction:
- CPA: 0 — unchanged
- ROAS: 0 — false positive confirmed eliminated
- Conversion rate: 9 — all 9 survived (their p-values were genuinely small)

The key change was the ROAS result. Without correction, Facebook vs Instagram would have
been reported as a significant finding (p=0.027). With Bonferroni, the adjusted threshold
was 0.0033 — and that result clearly failed. This is a perfect example of why correction
is essential: without it, that result would have been presented to the CMO as evidence that
Facebook has meaningfully different ROAS than Instagram, which is not supported by the data.

The conversion rate results surviving FDR does not change the business conclusion, because
the effect sizes remain negligible regardless. Correction handles false positives, but it
cannot address the problem of statistically significant but practically irrelevant findings
caused by very large sample sizes.

---

## 3. What are the limitations of this analysis?

**Dataset limitations:**
The extreme uniformity of metrics across all channels suggests the dataset may have been
generated with a fixed distribution per metric rather than reflecting true real-world channel
variability. In practice, Email typically has much lower cost and higher ROAS than Display or
Video — the absence of these differences raises questions about data authenticity.

**No revenue column:**
The dataset provides a pre-calculated ROI/ROAS but not raw revenue and cost separately.
This means we could not calculate Profit or Profit Margin from first principles, and had
to trust the pre-computed values.

**No causal inference:**
Statistical tests tell us whether differences exist, not why they exist. Even if Email had
a significantly lower CPA, we could not conclude from this data alone that shifting budget
to Email would maintain that performance at scale.

**No multi-touch attribution:**
Each campaign is treated independently. In reality, a customer might see a YouTube ad,
click a Google Ads result, and convert via an Email campaign. The conversion would be
attributed to Email, undervaluing upper-funnel channels.

**Cross-sectional data:**
The analysis treats all 200,000 campaigns as independent observations. In practice, campaigns
from the same company or in the same time period are correlated, which violates the
independence assumption of both t-tests and Fisher's exact test.

**Power too high for practical use:**
With 33,000+ campaigns per channel, the tests have essentially infinite power. This means
the absence of significant CPA results is a genuine finding (channels really are equivalent),
but the presence of significant conversion rate results is an artefact of sample size.
Setting a Minimum Detectable Effect threshold before testing would have been more appropriate.

---

## 4. How would you communicate these findings to non-technical stakeholders?

The key message to a CMO would be framed around three points, without statistical jargon:

**"The channels are performing equally."**
We analysed 200,000 campaigns across 6 channels over a full year. The cost to acquire a
customer is approximately the same on all channels — around $12,500. No channel is
significantly cheaper or more expensive than any other.

**"The small differences we see are noise, not signal."**
Some tests showed differences, but when we looked at the actual numbers, the largest
difference in conversion rate was less than one-tenth of a percentage point. That translates
to about 9 extra conversions per 18 million clicks — not something worth making budget
decisions about.

**"Don't make big moves — but do dig deeper within channels."**
The data does not support a major budget reallocation between channels. What it does suggest
is that the real opportunity is inside each channel: which campaign types, audiences, and
creative formats perform best? That is where we should look next.

The visual that would work best for a non-technical audience: the confidence interval chart,
showing all 6 channels with overlapping error bars. When you see bars that completely overlap,
the message is intuitive — "these are the same."

---
*This reflection was written as part of the Week 7 Statistical Analysis Lab at Ironhack.*
