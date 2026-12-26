import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

import boto3

URL = os.environ.get("TARGET_URL", "https://intakesystem.vercel.app")
TABLE_NAME = os.environ.get("TABLE_NAME", "uptime-checks")

table = boto3.resource("dynamodb").Table(TABLE_NAME)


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
    table.put_item(Item=result)
    print(result)
    return result
