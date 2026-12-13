# Simple MapReduce Program – Sales Revenue by Category

A small **Hadoop MapReduce program using Hadoop Streaming and Python** that reads sales orders and calculates the **total revenue per product category** (`quantity × unit_price`). It is the simplest complete example of the map, shuffle/sort and reduce steps.

> **Prerequisite:** a working Hadoop 3.3.6 setup on Windows (HDFS and YARN running, HDFS at `hdfs://localhost:19000`), as described in the **Hadoop_setup_win11** repository, and Python 3.

## Technologies Used

- Apache Hadoop 3.3.6
- Hadoop Streaming
- Python 3
- HDFS
- Windows 11

## Project Structure

```text
Hadoop-Simple-MapReduce/
│
├── data/
│   └── sales.csv
│
├── mapper.py
├── reducer.py
├── README.md
│
└── troubleshoot/
    └── README.md
```

## 1. How the Program Works

Input line: `order_id, region, category, product, quantity, unit_price`

| Step | What happens |
|---|---|
| **Map** | Each line becomes `category <TAB> revenue`. Example: `1002,South,Grocery,Rice,5,900` → `Grocery	4500` |
| **Shuffle and sort** | Hadoop groups and sorts all pairs by key (category) |
| **Reduce** | The reducer adds up the revenue of each category |

## 2. Create the Project Files

### 1. Create the project directory

```cmd
mkdir C:\data\sales_mr
cd /d C:\data\sales_mr
```

### 2. Create the sales CSV file

Notepad opens; click **Yes** to create the file, paste the data and save.

```cmd
notepad C:\data\sales_mr\sales.csv
```

```csv
1001,North,Electronics,Laptop,1,55000
1002,South,Grocery,Rice,5,900
1003,East,Clothing,Shirt,3,1200
1004,North,Grocery,Oil,2,650
1005,South,Electronics,Phone,2,20000
1006,East,Books,Novel,4,350
```

### 3. Create mapper.py

```cmd
notepad C:\data\sales_mr\mapper.py
```

```python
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
```

### 4. Create reducer.py

```cmd
notepad C:\data\sales_mr\reducer.py
```

```python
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
```

### 5. Verify the project files

```cmd
dir C:\data\sales_mr
```

You must see `sales.csv`, `mapper.py` and `reducer.py` (not `.txt` at the end). The same files are also in this repo.

## 3. Test Locally First (no Hadoop needed)

A pipe imitates MapReduce: the mapper, a sort, then the reducer.

```cmd
python --version
cd /d C:\data\sales_mr
type sales.csv | python mapper.py
type sales.csv | python mapper.py | sort | python reducer.py
```

The first command shows the mapper output (6 lines). The second must print:

```text
Books	1400
Clothing	3600
Electronics	95000
Grocery	5800
```

Check by hand: Electronics = 55000 + 2 × 20000 = 95000, Grocery = 5 × 900 + 2 × 650 = 5800.

## 4. Run on Hadoop

### Step 1: Start Hadoop (HDFS and YARN)

MapReduce on your cluster runs on YARN, so start both:

```cmd
cd /d C:\Hadoop\hadoop-3.3.6\sbin
start-dfs.cmd
start-yarn.cmd
jps
```

`jps` must show `NameNode`, `DataNode`, `ResourceManager` and `NodeManager`. Check the HDFS address and that HDFS answers:

```cmd
hdfs getconf -confKey fs.defaultFS
hdfs dfs -ls /
```

The first command must print `hdfs://localhost:19000` (the address from the Hadoop setup repo). If a later command says `Name node is in safe mode`, wait about 30 seconds after starting and run `hdfs dfsadmin -safemode get` until it prints `Safe mode is OFF`. Web interfaces: NameNode at http://localhost:9870 and ResourceManager at http://localhost:8088.

### Step 2: Upload the data to HDFS

```cmd
hdfs dfs -mkdir -p /sales_data/input
hdfs dfs -put -f C:\data\sales_mr\sales.csv /sales_data/input
hdfs dfs -ls /sales_data/input
```

### Step 3: Run the job

Confirm the streaming jar name first:

```cmd
dir C:\Hadoop\hadoop-3.3.6\share\hadoop\tools\lib\hadoop-streaming*.jar
```

Then run it (the output folder must **not** exist, so it is removed first):

```cmd
cd /d C:\data\sales_mr
hdfs dfs -rm -r -f /sales_data/output
hadoop jar C:\Hadoop\hadoop-3.3.6\share\hadoop\tools\lib\hadoop-streaming-3.3.6.jar ^
-files "mapper.py,reducer.py" ^
-mapper "python mapper.py" ^
-reducer "python reducer.py" ^
-input /sales_data/input/sales.csv ^
-output /sales_data/output
```

Notes:

- Command Prompt shows `More?` after each `^` line. This is normal.
- Keep the quotes around `"mapper.py,reducer.py"`.
- Wait for `Job job_... completed successfully`.
- While it runs, open http://localhost:8088 to see the job in the ResourceManager.

### Step 4: View the output

```cmd
hdfs dfs -ls /sales_data/output
hdfs dfs -cat /sales_data/output/part-00000
```

Expected:

```text
Books	1400
Clothing	3600
Electronics	95000
Grocery	5800
```

`_SUCCESS` in the output folder means the job finished correctly. In http://localhost:8088 the application shows state `FINISHED` and status `SUCCEEDED`.

Stop Hadoop when you finish:

```cmd
cd /d C:\Hadoop\hadoop-3.3.6\sbin
stop-yarn.cmd
stop-dfs.cmd
```

## 5. Try It Yourself

- Change the mapper key from `parts[2]` (category) to `parts[1]` (region) to get revenue per region.
- Count orders per category by emitting `1` instead of the revenue.

If a step fails, see [troubleshoot/README.md](troubleshoot/README.md).
