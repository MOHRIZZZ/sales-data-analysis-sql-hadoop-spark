#!/bin/bash
# Installs everything on Ubuntu Linux. Run it once: ./setup.sh
# Running it again resets the database to the 10,000 deals in data/deals.csv.
set -e
cd "$(dirname "$0")"

echo "1/4 Installing PostgreSQL, Java and Python tools..."
sudo apt-get update -qq
sudo apt-get install -y -qq postgresql openjdk-11-jdk-headless openjdk-17-jdk-headless python3-venv wget > /dev/null

echo "2/4 Installing Flask and Spark..."
python3 -m venv venv
venv/bin/pip install -q -r requirements.txt

echo "3/4 Creating the database..."
sudo service postgresql start
ME="$(id -un)"
as_postgres() { (cd /tmp && sudo -u postgres "$@"); }
as_postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname = '$ME'" | grep -q 1 || as_postgres createuser "$ME"
as_postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname = 'sales_db'" | grep -q 1 || as_postgres createdb -O "$ME" sales_db
psql -q -v ON_ERROR_STOP=1 -d sales_db -f sales_database.sql > /dev/null
psql -q -v ON_ERROR_STOP=1 -d sales_db -f load_data.sql

echo "4/4 Downloading Hadoop (about 700 MB, only the first time)..."
if [ ! -x hadoop-3.3.6/bin/hadoop ]; then
  wget -c -nv --show-progress https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz
  tar -xzf hadoop-3.3.6.tar.gz
  rm hadoop-3.3.6.tar.gz
fi

echo "Done! Now run: ./start.sh"
