import uuid
from google.cloud import storage

BUCKET = "communitybridge-assets-0134408223"
PROJECT = "gen-lang-client-0134408223"

async def upload_to_gcs(data: bytes, content_type: str, prefix: str = "files") -> str:
    client = storage.Client(project=PROJECT)
    bucket = client.bucket(BUCKET)
    filename = f"{prefix}/{uuid.uuid4().hex}.{'mp3' if 'audio' in content_type else 'png'}"
    blob = bucket.blob(filename)
    blob.upload_from_string(data, content_type=content_type)
    blob.make_public()
    return f"https://storage.googleapis.com/{BUCKET}/{filename}"
