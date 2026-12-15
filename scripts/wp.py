#!/usr/bin/env python3
"""WordPress REST helper for the mgwz-publisher skill.

Credentials come from environment variables only, never from this file,
arguments, or logs:

  WP_SITE_URL       e.g. https://www.mgwz.com
  WP_USERNAME       WordPress username
  WP_APP_PASSWORD   WordPress application password (HTTP Basic)

Usage:
  wp.py me
  wp.py upload-media <file>
  wp.py search-tag <query>
  wp.py create-tag <name> <slug>
  wp.py create-post <json-file>
  wp.py get-post <id>
  wp.py update-post <id> <json-file>
  wp.py get-media <id>
  wp.py delete-media <id>
"""

import base64
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request


def _config():
    site = os.environ.get("WP_SITE_URL", "").rstrip("/")
    user = os.environ.get("WP_USERNAME", "")
    password = os.environ.get("WP_APP_PASSWORD", "")
    if not site or not user or not password:
        print(
            "missing WP_SITE_URL / WP_USERNAME / WP_APP_PASSWORD "
            "environment variables; see config.example.env",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return site, user, password


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, data=None, headers=None):
    site, user, password = _config()
    req = urllib.request.Request(site + path, data=data, method=method)
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    req.add_header("Authorization", f"Basic {token}")
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code}: {body[:1000]}", file=sys.stderr)
        raise SystemExit(1)


def post_summary(post):
    rendered = (post.get("content") or {}).get("rendered", "")
    return {
        "id": post.get("id"),
        "link": post.get("link"),
        "slug": post.get("slug"),
        "status": post.get("status"),
        "title": (post.get("title") or {}).get("rendered"),
        "featured_media": post.get("featured_media"),
        "categories": post.get("categories"),
        "tags": post.get("tags"),
        "content_has_img": "<img" in rendered,
        "content_len": len(rendered),
        "img_srcs": re.findall(r'<img[^>]+src="([^"]+)"', rendered)[:3],
    }


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    cmd = argv[1]

    if cmd == "me":
        print(json.dumps(call("GET", "/wp-json/wp/v2/users/me"), ensure_ascii=False))
    elif cmd == "upload-media":
        path = argv[2]
        with open(path, "rb") as fh:
            data = fh.read()
        ctype, _ = mimetypes.guess_type(path)
        headers = {
            "Content-Type": ctype or "application/octet-stream",
            "Content-Disposition": f'attachment; filename="{path.split("/")[-1]}"',
        }
        media = call("POST", "/wp-json/wp/v2/media", data=data, headers=headers)
        print(json.dumps({
            "id": media.get("id"),
            "source_url": media.get("source_url"),
            "file": (media.get("media_details") or {}).get("file"),
        }, ensure_ascii=False))
    elif cmd == "search-tag":
        query = urllib.parse.quote(argv[2])
        tags = call("GET", f"/wp-json/wp/v2/tags?search={query}&per_page=100")
        print(json.dumps(
            [{"id": t["id"], "name": t["name"], "slug": t["slug"]} for t in tags],
            ensure_ascii=False))
    elif cmd == "create-tag":
        # Positional args only: create-tag <name> <slug>. Do not pass --slug;
        # WordPress would sanitize it to the literal slug "slug".
        payload = {"name": argv[2], "slug": argv[3]}
        tag = call("POST", "/wp-json/wp/v2/tags",
                   data=json.dumps(payload).encode(),
                   headers={"Content-Type": "application/json"})
        print(json.dumps({"id": tag["id"], "name": tag["name"], "slug": tag["slug"]},
                         ensure_ascii=False))
    elif cmd == "create-post":
        with open(argv[2], encoding="utf-8") as fh:
            payload = json.load(fh)
        post = call("POST", "/wp-json/wp/v2/posts",
                    data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                    headers={"Content-Type": "application/json"})
        print(json.dumps(post_summary(post), ensure_ascii=False))
    elif cmd == "get-media":
        media = call("GET", f"/wp-json/wp/v2/media/{argv[2]}")
        print(json.dumps({
            "id": media.get("id"),
            "source_url": media.get("source_url"),
            "status": media.get("status"),
        }, ensure_ascii=False))
    elif cmd == "delete-media":
        # force=true: permanently delete the file and its generated sizes.
        # Only call this on a media id that is no longer referenced by any
        # post (never on the final featured_media / body image).
        media = call("DELETE", f"/wp-json/wp/v2/media/{argv[2]}?force=true")
        previous = media.get("previous") or {}
        print(json.dumps({
            "id": media.get("id") or previous.get("id"),
            "deleted": media.get("deleted", True),
            "previous_status": previous.get("status"),
        }, ensure_ascii=False))
    elif cmd == "get-post":
        post = call("GET", f"/wp-json/wp/v2/posts/{argv[2]}")
        print(json.dumps(post_summary(post), ensure_ascii=False))
    elif cmd == "update-post":
        with open(argv[3], encoding="utf-8") as fh:
            payload = json.load(fh)
        post = call("POST", f"/wp-json/wp/v2/posts/{argv[2]}",
                    data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                    headers={"Content-Type": "application/json"})
        print(json.dumps(post_summary(post), ensure_ascii=False))
    else:
        print(f"unknown command: {cmd}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
