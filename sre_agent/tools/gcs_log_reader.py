from google.cloud import storage

def read_log_file(bucket_name: str) -> str:
    client = storage.Client()

    bucket = client.bucket(bucket_name)
    blob = bucket.blob("logs/log.txt")

    return blob.download_as_text()