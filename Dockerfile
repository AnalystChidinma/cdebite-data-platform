FROM apache/airflow:3.1.0-python3.12

WORKDIR /opt/airflow

# Install Airflow and ingestion dependencies
COPY requirements-airflow.txt .

RUN pip install --no-cache-dir \
    -r requirements-airflow.txt \
    && pip check

# Install dbt and Elementary separately
COPY requirements-dbt.txt .

RUN python -m venv dbt_venv \
    && dbt_venv/bin/pip install --no-cache-dir -r requirements-dbt.txt \
    && dbt_venv/bin/pip check

# Package project code
COPY airflow/dags/ dags/
COPY airflow/include/ include/
COPY ingestion/ ingestion/

COPY --chown=airflow:root cdebite_dbt/ cdebite_dbt/
RUN chmod -R g+rwX /opt/airflow/cdebite_dbt
RUN chmod -R g+rwX \
    /opt/airflow/dbt_venv/lib/python3.12/site-packages/elementary/monitor/dbt_project

COPY sql/ sql/
COPY validation/ validation/

ENV PYTHONPATH=/opt/airflow

RUN mkdir -p reports