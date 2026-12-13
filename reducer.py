import sys

# Input arrives sorted by key, so all lines of one category are together.
current_key = None
total = 0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    key, value = line.split('\t', 1)

    if key != current_key:
        if current_key is not None:
            print(f"{current_key}\t{total}")
        current_key = key
        total = 0

    total += int(value)

if current_key is not None:
    print(f"{current_key}\t{total}")
