-- The year comparison excludes January through August in both years.
WITH matched AS (
 SELECT substr(month,1,4) AS yr, segment, SUM(gross) AS g, SUM(discount) AS d,
        SUM(cost) AS c, SUM(profit) AS p
 FROM financials WHERE substr(month,6,2) BETWEEN '09' AND '12'
 GROUP BY yr, segment
), shifts AS (
 SELECT segment, yr, LAG(p) OVER w AS start_profit, g-LAG(g) OVER w AS gross_effect,
        LAG(d) OVER w-d AS discount_effect, LAG(c) OVER w-c AS cost_effect, p AS end_profit
 FROM matched WINDOW w AS (PARTITION BY segment ORDER BY yr)
)
SELECT segment, start_profit, gross_effect, discount_effect, cost_effect, end_profit,
       end_profit-start_profit-gross_effect-discount_effect-cost_effect AS residual
FROM shifts WHERE yr='2014' ORDER BY end_profit-start_profit DESC;
