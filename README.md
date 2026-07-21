# IoT Sensor Data Analytics

Big data analytics pipeline for IoT sensor monitoring, built with Apache Spark, Spark MLlib, and Hadoop (HDFS + MapReduce). Analyzes 5,000 sensor readings across 100 devices to surface operational trends, predict device alert status, and flag faulty devices for predictive maintenance.

## What it does

- Loads and explores 5,000 IoT sensor readings (temperature, humidity, gas, smoke, battery level) across 100 devices using Spark DataFrames
- Computes summary statistics and hourly temperature trends
- Trains a decision tree classifier to predict device alert status
- Applies K-Means clustering to segment devices into healthy vs. faulty groups based on sensor patterns
- Uploads the dataset to HDFS and computes average temperature via a Hadoop Streaming MapReduce job, as a distributed-processing path alongside the Spark pipeline

## Results

| Metric | Value |
|---|---|
| Total records | 5,000 |
| Devices monitored | 100 |
| Max smoke level | 99.97 |
| Avg battery level | 59.66% |
| Decision tree accuracy | 98.7% |
| Avg temperature (MapReduce) | 29.89°C |

Clustering separates devices into two groups almost entirely on smoke level — one cluster averaging ~74 (faulty) and the other ~24 (healthy) — while battery and temperature spread similarly across both, meaning smoke level is the dominant signal for device health.

![Healthy vs. faulty device clusters](images/cluster_plot.png)

## Tech stack

Apache Spark (PySpark, Spark MLlib) · Hadoop (HDFS, MapReduce Streaming) · Python

## Repo structure

    ├── spark_analysis.py
    ├── mapreduce/
    │   ├── mapper.py
    │   └── reducer.py
    ├── images/
    │   └── cluster_plot.png
    ├── IoT_Sensor_Data.csv
    └── README.md

## Running it

**Spark analysis**

    spark-submit spark_analysis.py

**MapReduce (Hadoop)**

    hdfs dfs -mkdir -p /iot
    hdfs dfs -put IoT_Sensor_Data.csv /iot/

    hadoop jar $(find $(brew --prefix hadoop)/libexec/share/hadoop/tools/lib -name "hadoop-streaming-*.jar") \
      -files mapreduce/mapper.py,mapreduce/reducer.py \
      -mapper "python3 mapper.py" \
      -reducer "python3 reducer.py" \
      -input /iot/IoT_Sensor_Data.csv \
      -output /iot/avg_temp_out

    hdfs dfs -cat "/iot/avg_temp_out/part-*"
