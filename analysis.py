import sys
from pyspark.sql import SparkSession, functions as F
import matplotlib.pyplot as plt

INPUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "output_incidents"

def main():
    spark = SparkSession.builder.appName("AmbulanceResponseAnalysis").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    df = spark.read.parquet(INPUT_PATH)

    summary = (
        df.groupBy("borough")
        .agg(
            F.count("*").alias("total_incidents"),
            F.round(F.avg("response_min"), 2).alias("avg_response_min"),
            F.round(F.avg("is_delayed") * 100, 2).alias("delayed_percentage")
        )
        .orderBy("borough")
    )
    summary.show(truncate=False)
    result = summary.toPandas()

    plt.figure(figsize=(9, 5))
    plt.bar(result["borough"], result["avg_response_min"])
    plt.title("Average Ambulance Response Time by Area")
    plt.xlabel("Area")
    plt.ylabel("Average response time (minutes)")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig("avg_response_by_borough.png", dpi=160)
    plt.close()

    plt.figure(figsize=(9, 5))
    plt.bar(result["borough"], result["delayed_percentage"])
    plt.title("Delayed Incidents by Area")
    plt.xlabel("Area")
    plt.ylabel("Delayed incidents (%)")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig("delayed_incidents_by_borough.png", dpi=160)
    plt.close()

    print("Charts saved: avg_response_by_borough.png, delayed_incidents_by_borough.png")
    spark.stop()

if __name__ == "__main__":
    main()
