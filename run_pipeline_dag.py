from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

PROJECT = "/mnt/d/Sacred"
PYTHON = f"{PROJECT}/.venv/bin/python"

with DAG(
    dag_id="sacred_text_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["etl", "spark", "portfolio"],
) as dag:

    ingest = BashOperator(
        task_id="ingest_stage",
        bash_command=f"{PYTHON} -c 'from main import ingest_all; ingest_all()'",
    )

    standardize = BashOperator(
        task_id="standardize_stage",
        bash_command=f"{PYTHON} -c 'from main import standardize_all; standardize_all()'",
    )

    build_dataset = BashOperator(
        task_id="build_dataset_stage",
        bash_command=f"{PYTHON} -c 'from main import build_dataset_all; build_dataset_all()'",
    )

    spark_analysis = BashOperator(
        task_id="spark_analysis",
        bash_command=f"""
        set -e
        cd {PROJECT}
        spark-submit --master local[*] {PROJECT}/spark_analysis.py
        """,
    )

    ingest >> standardize >> build_dataset >> spark_analysis