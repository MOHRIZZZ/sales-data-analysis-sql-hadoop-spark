#!/bin/bash
# Runs the two Spark SQL queries.
# Usage: ./spark/run_spark.sh [csv file]
set -e
cd "$(dirname "$0")/.."
export JAVA_HOME="${SPARK_JAVA:-/usr/lib/jvm/java-17-openjdk-$(dpkg --print-architecture)}"
export SPARK_LOCAL_IP=127.0.0.1
unset HADOOP_HOME SPARK_HOME
if [ ! -x venv/bin/python ]; then
  echo "Spark is not installed. Run ./setup.sh first." >&2
  exit 1
fi
venv/bin/python spark/spark_analysis.py "${1:-data/deals.csv}"
