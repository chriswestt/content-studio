"""Download a Google Drive file by id via Composio (read-only). usage: drive_get.py FILE_ID OUT_PATH"""
import sys, urllib.request, shutil
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import cx
r = cx.run("GOOGLEDRIVE_DOWNLOAD_FILE", {"fileId": sys.argv[1]})
url = r["data"]["downloaded_file_content"]["s3url"]
with urllib.request.urlopen(url, timeout=3600) as src, open(sys.argv[2], "wb") as out:
    shutil.copyfileobj(src, out, 1 << 22)
print("saved", sys.argv[2])
