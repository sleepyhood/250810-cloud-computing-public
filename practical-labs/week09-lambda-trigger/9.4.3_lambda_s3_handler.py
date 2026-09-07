# app.py
import logging, urllib.parse, boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)
s3 = boto3.client("s3")


def lambda_handler(event, context):
    rid = getattr(context, "aws_request_id", "n/a")
    rec = event["Records"][0]
    bucket = rec["s3"]["bucket"]["name"]
    key = urllib.parse.unquote_plus(rec["s3"]["object"]["key"])
    head = s3.head_object(Bucket=bucket, Key=key)  # 권한/암호화 조기 검증
    logger.info(
        {
            "evt": "head_ok",
            "bucket": bucket,
            "key": key,
            "size": head.get("ContentLength"),
            "rid": rid,
        }
    )
    return {"ok": True}
