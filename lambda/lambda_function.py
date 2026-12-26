import os
import time
import urllib.error
import urllib.request

URL = os.environ.get("TARGET_URL", "https://intakesystem.vercel.app")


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
        "up": status == 200,
        "status": status,
        "ms": round((time.time() - start) * 1000),
    }
    print(result)
    return result
