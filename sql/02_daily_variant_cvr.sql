-- Daily CVR per variant for a given campaign (pseudo-BigQuery style)
SELECT
  date,
  variant,
  SUM(impressions) AS impressions,
  SUM(clicks) AS clicks,
  SUM(conversions) AS conversions,
  SAFE_DIVIDE(SUM(conversions), SUM(clicks)) AS cvr
FROM campaign_performance
WHERE campaign = @campaign_name
GROUP BY date, variant
ORDER BY date, variant;
