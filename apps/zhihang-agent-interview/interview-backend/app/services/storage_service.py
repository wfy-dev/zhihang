from minio import Minio
from minio.error import S3Error
import io
import uuid
from datetime import timedelta

import os

MINIO_INTERNAL_HOST = os.getenv("MINIO_INTERNAL_HOST", "minio:9000")
MINIO_EXTERNAL_HOST = os.getenv("MINIO_EXTERNAL_HOST", "localhost:9005")

# 初始化 MinIO 客户端
minio_client = Minio(
    MINIO_INTERNAL_HOST,  # API 端口
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)

BUCKET_NAME = "zhihang"  # 使用真实的 MinIO 桶名

def ensure_bucket_exists():
    """
    确保存储桶存在，不存在则创建
    """
    try:
        import json
        found = minio_client.bucket_exists(BUCKET_NAME)
        if not found:
            minio_client.make_bucket(BUCKET_NAME)
            print(f"✅ 已创建 MinIO 存储桶: {BUCKET_NAME}")
        else:
            print(f"📦 MinIO 存储桶已存在: {BUCKET_NAME}")
            
        # 设置公开读策略，否则前端无法直接播放视频
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {"AWS": "*"},
                    "Action": "s3:GetObject",
                    "Resource": f"arn:aws:s3:::{BUCKET_NAME}/*"
                }
            ]
        }
        minio_client.set_bucket_policy(BUCKET_NAME, json.dumps(policy))
        print(f"✅ 已配置 MinIO 存储桶为公开读: {BUCKET_NAME}")
    except S3Error as e:
        print(f"❌ 检查/创建存储桶失败: {e}")
        raise

def upload_bytes_to_minio(file_bytes: bytes, original_filename: str) -> str:
    """
    将字节数据直接上传至 MinIO（无需先保存本地文件）
    
    Args:
        file_bytes: 文件的二进制数据
        original_filename: 原始文件名（用于生成唯一文件名）
    
    Returns:
        MinIO 中可访问的 URL
    """
    try:
        # 确保存储桶存在
        ensure_bucket_exists()
        
        # 生成唯一的对象名（保留原始扩展名）
        file_extension = original_filename.split('.')[-1] if '.' in original_filename else 'webm'
        object_name = f"{uuid.uuid4()}.{file_extension}"
        
        # 计算文件大小
        file_size = len(file_bytes)
        
        # 上传到 MinIO
        minio_client.put_object(
            BUCKET_NAME,
            object_name,
            io.BytesIO(file_bytes),
            file_size,
            content_type="video/webm"
        )
        
        # 生成可访问的 URL（给前端使用外部地址）
        video_url = f"http://{MINIO_EXTERNAL_HOST}/{BUCKET_NAME}/{object_name}"
        
        print(f"✅ 视频已成功上传至 MinIO")
        print(f"🔗 视频 URL: {video_url}")
        print(f"📄 对象名: {object_name}")
        
        return video_url
        
    except S3Error as e:
        print(f"❌ 上传至 MinIO 失败: {e}")
        raise Exception(f"MinIO 上传失败: {str(e)}")

def upload_file_to_minio(file_path: str, object_name: str = None) -> str:
    """
    将本地文件上传至 MinIO（备用方法）
    
    Args:
        file_path: 本地文件路径
        object_name: MinIO 中的对象名（可选，默认自动生成）
    
    Returns:
        MinIO 中可访问的 URL
    """
    try:
        # 确保存储桶存在
        ensure_bucket_exists()
        
        # 如果未指定对象名，则生成唯一的对象名
        if not object_name:
            filename = file_path.split('/')[-1]
            file_extension = filename.split('.')[-1] if '.' in filename else 'webm'
            object_name = f"{uuid.uuid4()}.{file_extension}"
        
        # 上传文件到 MinIO
        minio_client.fput_object(
            BUCKET_NAME,
            object_name,
            file_path,
            content_type="video/webm"
        )
        
        # 生成可访问的 URL（给前端使用外部地址）
        video_url = f"http://{MINIO_EXTERNAL_HOST}/{BUCKET_NAME}/{object_name}"
        
        print(f"✅ 本地文件已上传至 MinIO")
        print(f"🔗 视频 URL: {video_url}")
        
        return video_url
        
    except S3Error as e:
        print(f"❌ 上传文件至 MinIO 失败: {e}")
        raise Exception(f"MinIO 上传失败: {str(e)}")

def get_presigned_url(object_name: str) -> str:
    """
    生成一个带签名的临时下载/播放链接，默认 7 天有效
    """
    try:
        url = minio_client.presigned_get_object(
            bucket_name=BUCKET_NAME,
            object_name=object_name,
            expires=timedelta(days=7)
        )
        # 修复: MinIO SDK 内部会使用初始化时的 internal host，所以需要替换为外部 host
        url = url.replace(MINIO_INTERNAL_HOST, MINIO_EXTERNAL_HOST)
        return url
    except Exception as e:
        print(f"❌ 生成预签名 URL 失败: {e}")
        return f"http://localhost:9000/{BUCKET_NAME}/{object_name}"

def get_presigned_url_from_db_url(db_url: str) -> str:
    """
    由于存储桶已经被设置为公开读，直接返回外部可访问的直链即可。
    如果在 Docker 环境下生成签名 URL，然后再替换 Host 为 localhost，
    会导致 AWS V4 签名（包含 Host）校验失败 (SignatureDoesNotMatch)。
    动态替换：为了兼容已经保存为 localhost 的历史数据在服务器上也能播放，
    替换掉 db_url 中的 localhost 为 MINIO_EXTERNAL_HOST。
    """
    if db_url:
        if "localhost:9000" in db_url:
            db_url = db_url.replace("localhost:9000", MINIO_EXTERNAL_HOST)
    return db_url
