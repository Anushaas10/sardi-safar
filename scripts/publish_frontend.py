"""Put the web page online with AWS Amplify Hosting.

Run from the project folder:  python scripts/publish_frontend.py
The first run creates the website. Later runs update the same website.
"""

import io
import time
import urllib.request
import zipfile
from pathlib import Path

import boto3

REGION = "ap-south-1"
APP_NAME = "sardi-safar"
BRANCH = "main"
MAP_KEY_NAME = "sardi-safar-map"
FRONTEND = Path(__file__).resolve().parent.parent / "frontend"

amplify = boto3.client("amplify", region_name=REGION)


def find_or_create_app():
    """Get our Amplify app, creating it on the first run.

    In: nothing.
    Out: the app's id and its web domain.
    Why: running the script twice must not create two websites.
    """
    for page in amplify.get_paginator("list_apps").paginate():
        for app in page["apps"]:
            if app["name"] == APP_NAME:
                return app["appId"], app["defaultDomain"]
    app = amplify.create_app(name=APP_NAME, platform="WEB")["app"]
    amplify.create_branch(appId=app["appId"], branchName=BRANCH, stage="PRODUCTION")
    print("Created the Amplify app", app["appId"])
    return app["appId"], app["defaultDomain"]


def save_map_key():
    """Write the map key to frontend/map-key.js.

    In: nothing. Out: nothing.
    Why: the key is made by template.yaml. Browsers need it, but it does not
         belong in Git, so we fetch it fresh each time (the file is ignored by Git).
    """
    key = boto3.client("location", region_name=REGION).describe_key(KeyName=MAP_KEY_NAME)["Key"]
    (FRONTEND / "map-key.js").write_text(f'const MAP_KEY = "{key}";\n', encoding="utf-8")


def zip_frontend():
    """Pack the frontend folder into a zip file in memory.

    In: nothing.
    Out: the zip as bytes.
    Why: Amplify takes a direct upload as one zip file.
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(FRONTEND.rglob("*")):
            if path.is_file() and not path.name.startswith("."):
                archive.write(path, path.relative_to(FRONTEND).as_posix())
                print("  ", path.relative_to(FRONTEND).as_posix())
    return buffer.getvalue()


def main():
    """Upload the page, wait until it is live, and print its address."""
    save_map_key()
    app_id, domain = find_or_create_app()
    upload = amplify.create_deployment(appId=app_id, branchName=BRANCH)
    request = urllib.request.Request(upload["zipUploadUrl"], data=zip_frontend(), method="PUT")
    urllib.request.urlopen(request, timeout=30).close()
    amplify.start_deployment(appId=app_id, branchName=BRANCH, jobId=upload["jobId"])

    for _ in range(60):
        job = amplify.get_job(appId=app_id, branchName=BRANCH, jobId=upload["jobId"])
        status = job["job"]["summary"]["status"]
        if status in ("SUCCEED", "FAILED", "CANCELLED"):
            break
        time.sleep(2)
    print(f"{status}: https://{BRANCH}.{domain}")
    return 0 if status == "SUCCEED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
