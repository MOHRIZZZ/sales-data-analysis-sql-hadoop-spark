#!/bin/bash
# Counts the deals won by each salesperson with Hadoop MapReduce.
# Usage: ./hadoop/run_hadoop.sh [csv file]
set -e
cd "$(dirname "$0")/.."
PROJECT="$PWD"
INPUT="$(realpath "${1:-data/deals.csv}")"
OUT="$PROJECT/output"
LOG="$OUT/hadoop_log.txt"

export JAVA_HOME="${HADOOP_JAVA:-/usr/lib/jvm/java-11-openjdk-$(dpkg --print-architecture)}"
export HADOOP_HOME="$PROJECT/hadoop-3.3.6"
HADOOP="$HADOOP_HOME/bin/hadoop"
if [ ! -x "$HADOOP" ]; then
  echo "Hadoop is not installed. Run ./setup.sh first." >&2
  exit 1
fi

mkdir -p "$OUT"
rm -rf "$OUT/hdfs" "$OUT/hadoop_result"
trap 'echo "Hadoop failed. See output/hadoop_log.txt" >&2' ERR

# 1. Store the file
"$HADOOP" fs -mkdir -p "$OUT/hdfs" 2> "$LOG"
"$HADOOP" fs -put "$INPUT" "$OUT/hdfs/deals.csv" 2>> "$LOG"

# 2. Run the MapReduce job
cd hadoop
"$HADOOP" jar "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -files mapper.py,reducer.py \
  -mapper mapper.py \
  -reducer reducer.py \
  -input "$OUT/hdfs/deals.csv" \
  -output "$OUT/hadoop_result" >> "$LOG" 2>&1

# 3. Show the result
"$HADOOP" fs -cat "$OUT/hadoop_result/part-*" 2>> "$LOG"
