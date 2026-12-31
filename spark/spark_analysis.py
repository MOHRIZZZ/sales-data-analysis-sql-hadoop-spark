# Analyzes the deals with Spark SQL and saves the answers to output/spark_result.json.
# Usage: python spark/spark_analysis.py [csv file]
import json
import os
import sys

from pyspark.sql import SparkSession

csv_file = sys.argv[1] if len(sys.argv) > 1 else "data/deals.csv"

spark = SparkSession.builder.master("local[*]").appName("SalesAnalysis").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
spark.read.csv(csv_file, header=True, inferSchema=True).createOrReplaceTempView("deals")

print("Query 1: Total revenue per salesperson")
revenue = spark.sql("""SELECT salesperson, SUM(value) AS revenue
                       FROM deals WHERE status = 'won'
                       GROUP BY salesperson ORDER BY revenue DESC""")
revenue.show()

print("Query 2: Which source wins the most deals?")
sources = spark.sql("""SELECT source, COUNT(*) AS deals_won
                       FROM deals WHERE status = 'won'
                       GROUP BY source ORDER BY deals_won DESC""")
sources.show()

result = {
    "revenue": [[row.salesperson, float(row.revenue)] for row in revenue.collect()],
    "sources": [[row.source, row.deals_won] for row in sources.collect()],
}
os.makedirs("output", exist_ok=True)
with open("output/spark_result.json", "w") as f:
    json.dump(result, f)

spark.stop()
