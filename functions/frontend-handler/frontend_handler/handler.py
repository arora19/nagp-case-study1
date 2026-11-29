import base64
import logging
import mimetypes
import os
from pathlib import PurePosixPath
from urllib.parse import unquote

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)
_s3_client = None


def get_s3_client():
    global _s3_client
    if _s3_client is None:
        _s3_client = boto3.client("s3")
    return _s3_client


def response(status_code: int, body: str = "", **headers: str) -> dict:
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": body,
        "isBase64Encoded": False,
    }


def object_key(raw_path: str) -> str | None:
    decoded = unquote(raw_path or "/")
    if "\\" in decoded or "\x00" in decoded:
        return None

    segments = [segment for segment in decoded.split("/") if segment]
    if any(segment in {".", ".."} for segment in segments):
        return None
    if not segments:
        return "index.html"

    path = PurePosixPath(*segments).as_posix()
    if decoded.endswith("/") or "." not in segments[-1]:
        return "index.html"
    return path


def lambda_handler(event: dict, context) -> dict:
    del context
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    if method not in {"GET", "HEAD"}:
        return response(
            405,
            "Method not allowed",
            **{"content-type": "text/plain; charset=utf-8", "allow": "GET, HEAD"},
        )

    key = object_key(event.get("rawPath", "/"))
    if key is None:
        return response(
            404,
            "Not found",
            **{"content-type": "text/plain; charset=utf-8", "cache-control": "no-store"},
        )

    bucket = os.getenv("FRONTEND_BUCKET_NAME")
    if not bucket:
        logger.error("Frontend bucket configuration is missing")
        return response(
            500,
            "Frontend unavailable",
            **{"content-type": "text/plain; charset=utf-8", "cache-control": "no-store"},
        )

    try:
        item = get_s3_client().get_object(Bucket=bucket, Key=key)
    except ClientError as error:
        code = str(error.response.get("Error", {}).get("Code", ""))
        if code in {"AccessDenied", "NoSuchKey", "403", "404"}:
            return response(
                404,
                "Not found",
                **{"content-type": "text/plain; charset=utf-8", "cache-control": "no-store"},
            )
        logger.error("Frontend object retrieval failed")
        return response(
            500,
            "Frontend unavailable",
            **{"content-type": "text/plain; charset=utf-8", "cache-control": "no-store"},
        )
    except Exception:
        logger.error("Frontend object retrieval failed")
        return response(
            500,
            "Frontend unavailable",
            **{"content-type": "text/plain; charset=utf-8", "cache-control": "no-store"},
        )

    content_type = item.get("ContentType") or mimetypes.guess_type(key)[0]
    headers = {
        "content-type": content_type or "application/octet-stream",
        "cache-control": item.get("CacheControl") or "no-cache",
        "x-content-type-options": "nosniff",
    }
    body = item["Body"]
    if method == "HEAD":
        close = getattr(body, "close", None)
        if close:
            close()
        return response(200, "", **headers)

    try:
        encoded = base64.b64encode(body.read()).decode("ascii")
    finally:
        close = getattr(body, "close", None)
        if close:
            close()
    return {
        "statusCode": 200,
        "headers": headers,
        "body": encoded,
        "isBase64Encoded": True,
    }
