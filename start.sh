#!/bin/bash
# Starts the database and the website.
set -e
cd "$(dirname "$0")"
sudo service postgresql start
echo "Open http://localhost:5000 in your browser (Ctrl+C to stop)"
venv/bin/python app.py
