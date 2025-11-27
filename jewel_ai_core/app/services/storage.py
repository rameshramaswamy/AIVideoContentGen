# app/services/storage.py
import boto3
from app.core.config import settings

class StorageService:
    def __init__(self):
        self.s3 = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket = settings.AWS_BUCKET_NAME

    def generate_presigned_url(self, tenant_id: str, project_id: str, filename: str, operation='put_object'):
        """
        Generates a secure upload URL.
        Path format: tenant_id/project_id/filename
        """
        key = f"{tenant_id}/{project_id}/{filename}"
        try:
            url = self.s3.generate_presigned_url(
                operation,
                Params={'Bucket': self.bucket, 'Key': key},
                ExpiresIn=3600
            )
            return url, key
        except Exception as e:
            print(f"Error generating presigned URL: {e}")
            return None, None

storage = StorageService()