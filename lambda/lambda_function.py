import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

import boto3
from boto3.dynamodb.conditions import Key

URL = os.environ.get("TARGET_URL", "https://intakesystem.vercel.app")
TABLE_NAME = os.environ.get("TABLE_NAME", "uptime-checks")
TOPIC_ARN = os.environ.get(
    "TOPIC_ARN", "arn:aws:sns:eu-west-2:425765300720:uptime-alerts"
)

table = boto3.resource("dynamodb").Table(TABLE_NAME)
sns = boto3.client("sns")


def was_up_last_time():
    response = table.query(
        KeyConditionExpression=Key("url").eq(URL),
        ScanIndexForward=False,
        Limit=1,
    )
    items = response["Items"]
    return items[0]["up"] if items else True


def lambda_handler(event, context):
    start = time.time()

    try:
        with urllib.request.urlopen(URL, timeout=5) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except OSError:
        status = None

    result = {
        "url": URL,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "up": status == 200,
        "status": status,
        "ms": round((time.time() - start) * 1000),
    }

    if result["up"] != was_up_last_time():
        word = "UP again" if result["up"] else "DOWN"
        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject=f"Website is {word}",
            Message=f"{URL} is {word}. Status: {status}. Time: {result['checked_at']}",
        )

    table.put_item(Item=result)
    print(result)
    return result
