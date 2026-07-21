import sys

total, count = 0.0, 0
for line in sys.stdin:
    _, value = line.strip().split("\t")
    total += float(value)
    count += 1

if count:
    print(f"Average Temperature\t{total / count:.2f}")
