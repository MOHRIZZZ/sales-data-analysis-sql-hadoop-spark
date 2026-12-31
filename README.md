# Sales Data Analysis using SQL, Hadoop and Spark

ADBMS final project by Mohriz Baloch, Muhammad Haris and Muhammad Ovais.

A small sales CRM. PostgreSQL stores the deals, Hadoop MapReduce counts the deals
each salesperson won, and Spark SQL finds the revenue and the best lead source.

## Run it on Linux (Ubuntu 22.04 or 24.04)

```bash
git clone https://github.com/MOHRIZZZ/sales-data-analysis-sql-hadoop-spark.git
cd sales-data-analysis-sql-hadoop-spark
./setup.sh    # only the first time, installs everything
./start.sh    # starts the website
```

Then open http://localhost:5000 and click **Run Hadoop** and **Run Spark**.

Use a folder path without spaces, because Hadoop does not handle them well.

## How it works

1. PostgreSQL holds 10,000 deals, loaded from `data/deals.csv`.
2. When you click a button, the website saves the deals table as a CSV file.
3. Hadoop or Spark reads that file and the website shows the result.

## Run each part alone

```bash
psql -d sales_db              # open the database
./hadoop/run_hadoop.sh        # Hadoop MapReduce
./spark/run_spark.sh          # Spark SQL
```

Expected results on `data/deals.csv` (4,052 won deals):

| Salesperson | Deals won (Hadoop) | Revenue (Spark) |
|---|---|---|
| Ali | 1,386 | 7,293,308 |
| Usman | 1,365 | 7,004,636 |
| Sara | 1,301 | 6,853,157 |

## Files

| File | What it does |
|---|---|
| `sales_database.sql` | Tables, constraints, trigger, view, index and example queries |
| `load_data.sql` | Loads the 10,000 deals into PostgreSQL |
| `data/` | The 10,000 deals and the script that made them |
| `hadoop/` | Mapper, reducer and the script that runs them |
| `spark/` | The two Spark SQL queries |
| `app.py`, `templates/` | The website |
| `Hadoop_and_Spark.py` | The original Google Colab version of the same analysis |

The report and slides use the same 10,000 deals, so their numbers match.
