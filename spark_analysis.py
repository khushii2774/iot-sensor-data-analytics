import builtins
from pyspark.sql import SparkSession
from pyspark.sql.functions import max, avg, min, col, to_timestamp, hour, when
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.classification import DecisionTreeClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.ml.clustering import KMeans
from pyspark.ml import Pipeline

spark = SparkSession.builder.appName("IoTSensorAnalytics").getOrCreate()

df = spark.read.csv("IoT_Sensor_Data.csv", header=True, inferSchema=True)
df.show(10)
print("Total records:", df.count())
df.printSchema()

df.select(max("Smoke_Level").alias("Max_Smoke_Level")).show()
df.filter(col("Battery_Level") < 20).show()
df.select(min("Battery_Level")).show()
df.select(avg("Battery_Level").alias("Avg_Battery_Level")).show()

df2 = df.withColumn("ts", to_timestamp("Timestamp", "dd-MM-yyyy HH:mm"))
hourly = (df2.withColumn("hour", hour("ts"))
             .groupBy("hour")
             .agg(avg("Temperature").alias("Avg_Temperature"))
             .orderBy("hour"))
hourly.show(24)

indexer = StringIndexer(inputCol="Status", outputCol="label")
assembler = VectorAssembler(
    inputCols=["Temperature", "Humidity", "Gas_Level", "Smoke_Level", "Battery_Level"],
    outputCol="features")
dt = DecisionTreeClassifier(labelCol="label", featuresCol="features")

train, test = df.randomSplit([0.8, 0.2], seed=42)
model = Pipeline(stages=[indexer, assembler, dt]).fit(train)
pred = model.transform(test)

pred.select("Status", "prediction").show(10)
acc = MulticlassClassificationEvaluator(
    labelCol="label", predictionCol="prediction", metricName="accuracy").evaluate(pred)
print("Decision tree accuracy:", acc)

feat = VectorAssembler(
    inputCols=["Temperature", "Smoke_Level", "Battery_Level"],
    outputCol="features").transform(df)
clustered = KMeans(k=2, seed=1).fit(feat).transform(feat)

clustered.groupBy("prediction").avg("Temperature", "Smoke_Level", "Battery_Level").show()

means = clustered.groupBy("prediction").avg("Smoke_Level").collect()
faulty_id = builtins.max(means, key=lambda r: r["avg(Smoke_Level)"])["prediction"]
result = clustered.withColumn(
    "Device_Health",
    when(col("prediction") == faulty_id, "faulty").otherwise("healthy"))
result.select("Device_ID", "prediction", "Device_Health").show(10)

spark.stop()
