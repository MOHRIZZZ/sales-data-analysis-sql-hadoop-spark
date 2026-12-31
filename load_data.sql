-- Replaces the 6 sample deals with the 10,000 deals from data/deals.csv.
-- Run sales_database.sql first, then this file from the project folder.
TRUNCATE deal_log, deals, salespersons RESTART IDENTITY CASCADE;

CREATE TEMP TABLE csv_deals (
  id INT, salesperson VARCHAR(50), source VARCHAR(20), value NUMERIC, status VARCHAR(10)
);
\copy csv_deals FROM 'data/deals.csv' WITH (FORMAT csv, HEADER true)

INSERT INTO salespersons(name)
SELECT DISTINCT salesperson FROM csv_deals ORDER BY salesperson;

INSERT INTO deals(salesperson_id, source, value, status)
SELECT s.id, c.source, c.value, c.status
FROM csv_deals c JOIN salespersons s ON s.name = c.salesperson
ORDER BY c.id;

SELECT COUNT(*) AS deals_loaded FROM deals;
