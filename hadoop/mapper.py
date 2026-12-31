#!/usr/bin/env python3
# Map step: for every won deal, print the salesperson's name and a 1.
# The header line is skipped because its status column is not "won".
import sys

for line in sys.stdin:
    deal_id, name, source, value, status = line.strip().split(",")
    if status == "won":
        print(name + "\t1")
