#!/usr/bin/env python3
# Reduce step: Hadoop sorts the names, so we just add up the 1s for each name.
import sys

current, total = None, 0
for line in sys.stdin:
    name, count = line.strip().split("\t")
    if name != current:
        if current:
            print(current + "\t" + str(total))
        current, total = name, 0
    total += int(count)
if current:
    print(current + "\t" + str(total))
