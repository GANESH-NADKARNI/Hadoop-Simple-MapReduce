import sys

# Input : order_id,region,category,product,quantity,unit_price
# Output: category <TAB> revenue (quantity * unit_price)
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    parts = line.split(',')
    if len(parts) != 6:
        continue

    try:
        category = parts[2]
        revenue = int(parts[4]) * int(parts[5])
    except ValueError:
        continue

    print(f"{category}\t{revenue}")
