!apt-get update -qq > /dev/null
!apt-get install -y -qq openjdk-11-jdk-headless openjdk-17-jdk-headless > /dev/null
!wget -c -q --show-progress https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz
!tar -xzf hadoop-3.3.6.tar.gz
!pip install -q pyspark
import os
os.environ["HADOOP_HOME"] = "/content/hadoop-3.3.6"
os.environ["JAVA_HOME"] = "/usr/lib/jvm/java-17-openjdk-amd64"
os.environ["PATH"] += ":/content/hadoop-3.3.6/bin"
HADOOP_JAVA = "/usr/lib/jvm/java-11-openjdk-amd64"
print("Setup done!")

import pandas as pd, numpy as np
rng = np.random.default_rng(1)
N = 10000
deals = pd.DataFrame({
    "id": range(1, N + 1),
    "salesperson": rng.choice(["Ali", "Sara", "Usman"], N),
    "source": rng.choice(["LinkedIn", "Email", "WhatsApp"], N),
    "value": rng.integers(500, 10001, N),
    "status": rng.choice(["won", "lost"], N, p=[0.4, 0.6]),
})
deals.to_csv("deals.csv", index=False)
deals.to_csv("deals_for_hadoop.csv", index=False, header=False)
print(deals.head())

open("mapper.py", "w").write('''#!/usr/bin/env python3
import sys
for line in sys.stdin:
    deal_id, name, source, value, status = line.strip().split(",")
    if status == "won":
        print(name + "\\t1")
''')
open("reducer.py", "w").write('''#!/usr/bin/env python3
import sys
current, total = None, 0
for line in sys.stdin:
    name, count = line.strip().split("\\t")
    if name != current:
        if current: print(current + "\\t" + str(total))
        current, total = name, 0
    total += int(count)
if current: print(current + "\\t" + str(total))
''')
import glob
!chmod +x mapper.py reducer.py
!rm -rf /content/hdfs /content/output
!JAVA_HOME={HADOOP_JAVA} hadoop fs -mkdir -p /content/hdfs
!JAVA_HOME={HADOOP_JAVA} hadoop fs -put deals_for_hadoop.csv /content/hdfs/
jar = glob.glob("/content/hadoop-3.3.6/share/hadoop/tools/lib/hadoop-streaming-*.jar")[0]
!JAVA_HOME={HADOOP_JAVA} hadoop jar {jar} -files mapper.py,reducer.py -mapper mapper.py -reducer reducer.py -input /content/hdfs/deals_for_hadoop.csv -output /content/output 2> hadoop_log.txt
print("Deals won per salesperson (Hadoop MapReduce):")
!JAVA_HOME={HADOOP_JAVA} hadoop fs -cat /content/output/part-*

from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("SalesAnalysis").getOrCreate()
spark.read.csv("deals.csv", header=True, inferSchema=True).createOrReplaceTempView("deals")

print("Query 1: Total revenue per salesperson")
spark.sql("""SELECT salesperson, SUM(value) AS revenue
             FROM deals WHERE status = 'won'
             GROUP BY salesperson ORDER BY revenue DESC""").show()

print("Query 2: Which source wins the most deals?")
spark.sql("""SELECT source, COUNT(*) AS deals_won
             FROM deals WHERE status = 'won'
             GROUP BY source ORDER BY deals_won DESC""").show()
