import os
from google.cloud import storage


def read_log_file(bucket_name: str) -> str:
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob("logs/log.txt")
    return blob.download_as_text()


def get_cloud_run_logs(service_name: str, region: str):
    bucket_name = os.environ["LOG_BUCKET"]  # e.g. "my-gcp-bucket"

    logs = read_log_file(bucket_name)

    return logs