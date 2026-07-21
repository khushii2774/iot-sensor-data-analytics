import sys

TEMP_COL = 2

for line in sys.stdin:
    fields = line.strip().split(",")
    try:
        print(f"temp\t{float(fields[TEMP_COL])}")
    except (IndexError, ValueError):
        continue
