-- SQLite. Amounts use ten-thousandths of a dollar to preserve fractional cents.
WITH RECURSIVE caps(pct) AS (
    SELECT 0 UNION ALL SELECT pct + 1 FROM caps WHERE pct < 15
), scenarios AS (
    SELECT pct, profit, MAX(0, discount - gross * pct / 100) AS saving
    FROM financials CROSS JOIN caps
    WHERE segment = 'Enterprise'
)
SELECT pct, SUM(saving > 0) AS affected_rows,
       SUM(saving) / 10000.0 AS savings_usd,
       SUM(profit + saving) / 10000.0 AS scenario_profit_usd
FROM scenarios GROUP BY pct ORDER BY pct;
