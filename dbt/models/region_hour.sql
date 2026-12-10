SELECT region,
       hour(ts) AS hour,
       count(*) AS n,
       avg(kwh) AS avg_kwh
FROM silver
GROUP BY 1, 2
