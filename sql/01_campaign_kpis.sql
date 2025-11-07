-- Aggregate campaign-level KPIs (similar to the Pandas implementation)
SELECT
  campaign,
  variant,
  SUM(impressions) AS impressions,
  SUM(clicks) AS clicks,
  SUM(conversions) AS conversions,
  SUM(cost) AS cost,
  SUM(revenue) AS revenue,
  SAFE_DIVIDE(SUM(clicks), SUM(impressions)) AS ctr,
  SAFE_DIVIDE(SUM(conversions), SUM(clicks)) AS cvr,
  SAFE_DIVIDE(SUM(cost), SUM(clicks)) AS cpc,
  SAFE_DIVIDE(SUM(cost), SUM(conversions)) AS cpa,
  SAFE_DIVIDE(SUM(revenue) - SUM(cost), SUM(cost)) AS roi
FROM campaign_performance
GROUP BY campaign, variant;
