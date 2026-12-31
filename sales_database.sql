DROP VIEW IF EXISTS sales_report;
DROP TABLE IF EXISTS deal_log, deals, salespersons CASCADE;

CREATE TABLE salespersons (
  id   SERIAL PRIMARY KEY,
  name VARCHAR(50) NOT NULL
);

CREATE TABLE deals (
  id             SERIAL PRIMARY KEY,
  salesperson_id INT NOT NULL REFERENCES salespersons(id),
  source         VARCHAR(20),
  value          NUMERIC NOT NULL CHECK (value > 0),
  status         VARCHAR(10) NOT NULL CHECK (status IN ('won','lost'))
);

CREATE TABLE deal_log (
  id        SERIAL PRIMARY KEY,
  deal_id   INT REFERENCES deals(id),
  logged_at TIMESTAMP DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION log_deal() RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO deal_log(deal_id) VALUES (NEW.id);
  RETURN NEW;
END; $$ LANGUAGE plpgsql;

CREATE TRIGGER deal_added AFTER INSERT ON deals
FOR EACH ROW EXECUTE FUNCTION log_deal();

CREATE VIEW sales_report AS
SELECT s.name, COUNT(*) AS deals_won, SUM(d.value) AS revenue
FROM deals d JOIN salespersons s ON d.salesperson_id = s.id
WHERE d.status = 'won'
GROUP BY s.name;

CREATE INDEX idx_deals_salesperson ON deals(salesperson_id);

INSERT INTO salespersons(name) VALUES ('Ali'), ('Sara'), ('Usman');
INSERT INTO deals(salesperson_id, source, value, status) VALUES
 (1,'LinkedIn',5000,'won'), (2,'Email',3000,'lost'), (3,'WhatsApp',7000,'won'),
 (1,'Email',2000,'won'),    (2,'LinkedIn',4500,'won'), (3,'Email',1500,'lost');

SELECT * FROM sales_report ORDER BY revenue DESC;
SELECT * FROM deal_log;

SELECT d.id, s.name, d.source, d.value, d.status
FROM deals d JOIN salespersons s ON d.salesperson_id = s.id
ORDER BY d.value DESC;

SELECT s.name,
       SUM(CASE WHEN d.status = 'won' THEN 1 ELSE 0 END) AS won,
       SUM(CASE WHEN d.status = 'lost' THEN 1 ELSE 0 END) AS lost
FROM salespersons s LEFT JOIN deals d ON d.salesperson_id = s.id
GROUP BY s.name ORDER BY won DESC;

SELECT source, COUNT(*) AS deals, SUM(value) AS total_value
FROM deals GROUP BY source ORDER BY total_value DESC;

SELECT id, source, value FROM deals
WHERE value > (SELECT AVG(value) FROM deals)
ORDER BY value DESC;

SELECT name, revenue FROM sales_report
ORDER BY revenue DESC, deals_won DESC LIMIT 1;

SELECT ROUND(100.0 * SUM(CASE WHEN status = 'won' THEN 1 ELSE 0 END) / COUNT(*), 1) AS win_rate_percent
FROM deals;
