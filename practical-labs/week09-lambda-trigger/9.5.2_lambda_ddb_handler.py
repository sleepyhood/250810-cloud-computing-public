# app.py
import logging
from boto3.dynamodb.types import TypeDeserializer

log = logging.getLogger()
log.setLevel(logging.INFO)
_deser = TypeDeserializer()

def _plain(av_map):
    if not av_map:
        return None
    return {k: _deser.deserialize(v) for k, v in av_map.items()}

def lambda_handler(event, context):
    rid = getattr(context, "aws_request_id", "n/a")
    for rec in event.get("Records", []):
        if rec.get("eventSource") != "aws:dynamodb":
            continue
        etype = rec["eventName"]  # INSERT / MODIFY / REMOVE
        dd = rec["dynamodb"]
        keys = _plain(dd.get("Keys"))
        newi = _plain(dd.get("NewImage"))
        oldi = _plain(dd.get("OldImage"))
        log.info({"evt":"ddb","type":etype,"keys":keys,
        "new":newi,"old":oldi,"rid":rid})
        # TODO: 유형별 처리 로직 (예: if etype=="INSERT": ...)
    return {"ok": True, "rid": rid}ㅈ