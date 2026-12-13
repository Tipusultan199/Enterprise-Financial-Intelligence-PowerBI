-- Negative-row exposure before offsetting positive contributions.
WITH by_market AS (
 SELECT country, SUM(MAX(0,-profit)) AS exposure,
        SUM(profit < 0) AS losses, COUNT(*) AS records
 FROM financials GROUP BY country
)
SELECT country, DENSE_RANK() OVER (ORDER BY exposure DESC) AS priority,
       exposure / 10000.0 AS exposure_usd,
       1.0 * exposure / NULLIF(SUM(exposure) OVER (), 0) AS share,
       1.0 * losses / records AS loss_rate,
       1.0 * SUM(exposure) OVER (ORDER BY exposure DESC, country
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
           / NULLIF(SUM(exposure) OVER (), 0) AS cumulative_share
FROM by_market ORDER BY priority, country;
