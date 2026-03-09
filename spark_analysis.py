import os, sys

from pathlib import Path
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, BooleanType
from pyspark.sql.functions import udf, lit
from pyspark.sql import DataFrame

# Read a Parquet file or directory of files
#df = spark.read.parquet("data/curated/corpus_parquet/gita_gutenberg/")
# or using the format method
#df = spark.read.format("parquet").load("data/curated/corpus_parquet/gita_gutenberg/")

PY = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = PY
os.environ["PYSPARK_PYTHON"] = PY

RED = "\033[31m"
COLOR_RESET = "\033[0m"

def _I_AM(text: str) -> None:
    if (". I am" in text) or text.startswith("I am") or (".I am" in text): #or ("I am" in text):
        return True
    else:
        return False
_I_AM_udf = udf(_I_AM, BooleanType())


term_to_search = "moon" # bread # glass
def termSearch(text: str) -> None:
    term = term_to_search
    if (term in text) or text.startswith(term):
        return True
    else:
        return False
termSearch_udf = udf(termSearch, BooleanType())


def print_df_Rows(df: DataFrame):
    for row in df.collect(): #rows
        print(f"-----------")
        print(f"{row["text_id"]}")
        print(f"{row["text"]}")
    
def print_df_Rows_IN_RED(df: DataFrame):
    for row in df.collect(): #rows
        print(f"{COLOR_RESET}-----------")
        print(f"John {row["text_id"]}")
        print(f"{RED}{row["text"]}")
    print(COLOR_RESET)


def main():
    spark = (
        SparkSession.builder
        .appName("SacredAnalysis")
        .config("spark.pyspark.driver.python", PY)
        .config("spark.pyspark.python", PY)
        .config("spark.hadoop.io.native.lib.available", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    schema = StructType([
        StructField("chapter_num", IntegerType(), False),
        StructField("chapter_title", StringType(), True),
        StructField("text_num", IntegerType(), False),
        StructField("speaker", StringType(), True),
        StructField("text", StringType(), False),
        StructField("text_id", StringType(), False),
    ])

    gospelOfJohn = spark.read.parquet("data/curated/corpus_parquet/gospelOfJohn/").withColumn("source", lit("Gospel of John"))
    #gospelJohn.show()
    gita = spark.read.parquet("data/curated/corpus_parquet/gita_gutenberg/").withColumn("source", lit("Bhagavad Gita"))
    #gita.show()

    combined_df = gita.unionByName(gospelOfJohn, allowMissingColumns=True)


    search = combined_df.withColumn("termSearch", termSearch_udf("text")).filter(F.col("termSearch") == True)
    search.show()
    print_df_Rows(search)


    

    spark.stop()

if __name__ == "__main__":
    main() 



    #krishna_i_am = gita.withColumn("_I_AM", _I_AM_udf("text")).filter(F.col("_I_AM") == True)
    #krishna_i_am.show()
    #print_df_Rows(krishna_i_am)

    #jesus_i_am = gospelJohn.withColumn("_I_AM", _I_AM_udf("text")).filter(F.col("_I_AM") == True)
    #jesus_i_am.show()
    #print_df_Rows_IN_RED(jesus_i_am)