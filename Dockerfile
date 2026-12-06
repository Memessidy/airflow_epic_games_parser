FROM apache/airflow:3.4.0

COPY requirements.txt /requirements.txt

# Keep Airflow pinned to the base image and use its compatible constraints.
RUN pip install --no-cache-dir \
    "apache-airflow==${AIRFLOW_VERSION}" \
    -r /requirements.txt \
    --constraint "${HOME}/constraints.txt"
