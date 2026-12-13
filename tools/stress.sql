WITH RECURSIVE caps(cap) AS (SELECT 0 UNION ALL SELECT cap+1 FROM caps WHERE cap<15),
losses(loss) AS (SELECT 0 UNION ALL SELECT loss+1 FROM losses WHERE loss<10),
scope AS (
 SELECT country AS market, gross, discount, cost FROM financials WHERE segment='Enterprise'
 UNION ALL SELECT '', gross, discount, cost FROM financials WHERE segment='Enterprise'
)
SELECT market, cap, loss,
 SUM(CASE WHEN 100*discount > gross*cap THEN 1 ELSE 0 END) AS changed,
 SUM(CASE WHEN 100*discount > gross*cap
          THEN gross*(100-cap)*(100-loss) ELSE (gross-discount)*10000 END
     -cost*10000) / 100000000.0 AS stressed_profit
FROM scope CROSS JOIN caps CROSS JOIN losses GROUP BY market,cap,loss;
