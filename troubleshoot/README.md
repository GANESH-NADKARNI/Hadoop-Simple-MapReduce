# Simple MapReduce – Troubleshooting

| Error or symptom | Cause and fix |
|---|---|
| `Cannot run program "python": CreateProcess error=2` | Hadoop cannot find Python. Use the full path in the command, for example `-mapper "C:\Python312\python.exe mapper.py"` and `-reducer "C:\Python312\python.exe reducer.py"`. Find it with `where python`. |
| `Output directory /sales_data/output already exists` | MapReduce never overwrites output. Run `hdfs dfs -rm -r -f /sales_data/output` and run the job again. |
| `Input path does not exist: /sales_data/input/sales.csv` | The upload step was skipped. Run `hdfs dfs -put -f C:\data\sales_mr\sales.csv /sales_data/input`. |
| `Streaming Command Failed!` / `subprocess failed with code 1` | The Python script crashed. Run the local test (`type sales.csv \| python mapper.py \| sort \| python reducer.py`) and fix the error shown. |
| `-files` error such as `mapper.py` not found | Run the command from the folder that contains `mapper.py` and `reducer.py` (`cd /d C:\data\sales_mr`) and keep the quotes around `"mapper.py,reducer.py"`. |
| `More?` appears after each `^` | Normal in Command Prompt. Keep pressing Enter, or paste the whole command at once. |
| `hadoop-streaming-3.3.6.jar` not found | Check the real file name with `dir C:\Hadoop\hadoop-3.3.6\share\hadoop\tools\lib\hadoop-streaming*.jar`. |
| `Connection refused` on port 19000 | HDFS is not running. Run `start-dfs.cmd` from `C:\Hadoop\hadoop-3.3.6\sbin` and check `jps`. HDFS must answer at `hdfs://localhost:19000` (`hdfs getconf -confKey fs.defaultFS`). |
| `Retrying connect to server: 0.0.0.0/0.0.0.0:8032` or the job stays at `ACCEPTED` | YARN is not running. Run `start-yarn.cmd` and check that `jps` lists `ResourceManager` and `NodeManager`. |
| Output is empty | The mapper skipped every line. Check the file has 6 comma-separated fields per line and no header row. |
| Local test prints output in the wrong order | The `sort` step is missing. The reducer needs sorted input. |
| Job is slow to start | Normal on a single machine. A tiny job takes 10 to 30 seconds. |
