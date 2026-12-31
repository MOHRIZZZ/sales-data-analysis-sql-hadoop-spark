# The website: shows the deals from PostgreSQL and runs Hadoop and Spark on them.
import csv
import json
import os
import subprocess
import threading
from decimal import Decimal, InvalidOperation

import psycopg2
from flask import Flask, jsonify, redirect, render_template, request

os.chdir(os.path.dirname(os.path.abspath(__file__)))
app = Flask(__name__)
job_lock = threading.Lock()  # only one Hadoop or Spark job at a time

SOURCES = ["LinkedIn", "Email", "WhatsApp"]
CSV_FILE = "output/deals.csv"


def query(sql, values=(), fetch=True):
    db = psycopg2.connect(dbname="sales_db")
    try:
        with db, db.cursor() as cur:
            cur.execute(sql, values)
            return cur.fetchall() if fetch else None
    finally:
        db.close()


def export_csv():
    """Save the deals table as a CSV file, so Hadoop and Spark read the latest data."""
    rows = query("""SELECT d.id, s.name, d.source, d.value, d.status
                    FROM deals d JOIN salespersons s ON d.salesperson_id = s.id
                    ORDER BY d.id""")
    os.makedirs("output", exist_ok=True)
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["id", "salesperson", "source", "value", "status"])
        writer.writerows(rows)


def run_job(script):
    """Export the deals, run a script on them and return (output, error)."""
    if not job_lock.acquire(blocking=False):
        return None, "Another job is still running. Wait for it to finish."
    try:
        export_csv()
        job = subprocess.run(["bash", script, CSV_FILE], capture_output=True, text=True, timeout=300)
        if job.returncode != 0:
            return None, job.stderr.strip()[-600:] or "The job failed."
        return job.stdout, None
    except subprocess.TimeoutExpired:
        return None, "The job took longer than 5 minutes and was stopped."
    finally:
        job_lock.release()


@app.get("/")
def home():
    total, won, revenue = query("""SELECT COUNT(*),
                                          COUNT(*) FILTER (WHERE status = 'won'),
                                          COALESCE(SUM(value) FILTER (WHERE status = 'won'), 0)
                                   FROM deals""")[0]
    return render_template(
        "index.html",
        total=total,
        won=won,
        revenue=revenue,
        win_rate=round(100 * won / total, 1) if total else 0,
        logged=query("SELECT COUNT(*) FROM deal_log")[0][0],
        report=query("SELECT name, deals_won, revenue FROM sales_report ORDER BY revenue DESC"),
        people=query("SELECT id, name FROM salespersons ORDER BY name"),
        sources=SOURCES,
        deals=query("""SELECT d.id, s.name, d.source, d.value, d.status
                       FROM deals d JOIN salespersons s ON d.salesperson_id = s.id
                       ORDER BY d.id DESC LIMIT 50"""),
    )


@app.post("/deals")
def add_deal():
    form = request.form
    try:
        person = int(form.get("salesperson", ""))
        value = Decimal(form.get("value", ""))
    except (ValueError, InvalidOperation):
        return "Please fill in every field correctly.", 400
    if form.get("source") not in SOURCES or not value.is_finite():
        return "Please fill in every field correctly.", 400
    try:
        query("INSERT INTO deals(salesperson_id, source, value, status) VALUES (%s, %s, %s, %s)",
              (person, form["source"], value, form.get("status")), fetch=False)
    except psycopg2.Error as error:  # the database refuses bad data, e.g. a negative value
        return "The database rejected this deal: " + (error.diag.message_primary or "error"), 400
    return redirect("/", code=303)


@app.post("/run/hadoop")
def run_hadoop():
    output, error = run_job("hadoop/run_hadoop.sh")
    if error:
        return jsonify(error=error), 500
    rows = [line.split("\t") for line in output.splitlines() if "\t" in line]
    return jsonify(won=sorted(([name, int(count)] for name, count in rows), key=lambda r: -r[1]))


@app.post("/run/spark")
def run_spark():
    output, error = run_job("spark/run_spark.sh")
    if error:
        return jsonify(error=error), 500
    with open("output/spark_result.json") as f:
        return jsonify(json.load(f))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
