import os
import sys
import random
from datetime import datetime, timedelta

from pyspark.sql import SparkSession, functions as F

AREAS = {
    "WHITEFIELD": (12.9698, 77.7500),
    "INDIRANAGAR": (12.9784, 77.6408),
    "KORAMANGALA": (12.9352, 77.6245),
    "JAYANAGAR": (12.9250, 77.5838),
    "ELECTRONIC CITY": (12.8399, 77.6770),
}

def make_records(count=1000, seed=42):
    """Create reproducible demonstration records. These are NOT real ambulance records."""
    random.seed(seed)
    start = datetime(2026, 1, 1, 6, 0, 0)
    rows = []
    area_names = list(AREAS)
    for i in range(1, count + 1):
        area = random.choices(area_names, weights=[18, 18, 21, 23, 20])[0]
        dispatch = start + timedelta(minutes=random.randint(0, 60 * 24 * 60))
        response_minutes = max(2, random.gauss(13.7, 3.8))
        arrival = dispatch + timedelta(minutes=response_minutes)
        rows.append((
            f"INC-{i:04d}", area, dispatch, arrival,
            round((arrival - dispatch).total_seconds() / 60, 2)
        ))
    return rows

def main():
    output_path = sys.argv[1] if len(sys.argv) > 1 else "output_incidents"
    spark = (
        SparkSession.builder
        .appName("BengaluruAmbulanceETL")
        .master("local[*]")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    schema = "incident_id STRING, borough STRING, dispatch_ts TIMESTAMP, arrival_ts TIMESTAMP, response_min DOUBLE"
    df = spark.createDataFrame(make_records(), schema=schema)
    df = (
        df.withColumn(
            "is_delayed",
            F.when(F.col("response_min") > 8.0, 1).otherwise(0)
        )
        .withColumn("incident_date", F.to_date("dispatch_ts"))
    )

    print("Generated incident records:", df.count())
    print("Area-wise summary:")
    df.groupBy("borough").agg(
        F.count("*").alias("total_incidents"),
        F.round(F.avg("response_min"), 2).alias("avg_response_min"),
        F.round(F.avg("is_delayed") * 100, 2).alias("delayed_percentage")
    ).orderBy("borough").show(truncate=False)

    df.write.mode("overwrite").parquet(output_path)
    print(f"Parquet data written to: {output_path}")
    spark.stop()

if __name__ == "__main__":
    main()
