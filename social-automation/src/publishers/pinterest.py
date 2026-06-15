"""Pinterest publisher (API v5). Creates a standard pin with the rendered image
sent inline as base64 (no external hosting needed), the SEO title/description,
and the destination tool URL as the pin link.

Live mode env:
  PINTEREST_ACCESS_TOKEN, PINTEREST_BOARD_ID
"""
import base64

import requests

from .base import BasePublisher

API = "https://api.pinterest.com/v5"


class PinterestPublisher(BasePublisher):
    platform = "pinterest"
    required_env = ["PINTEREST_ACCESS_TOKEN", "PINTEREST_BOARD_ID"]

    def describe_call(self, post, image_path):
        return {
            "endpoint": f"POST {API}/pins",
            "board_id": "<PINTEREST_BOARD_ID>",
            "title": post["title"],
            "description": post["caption"],
            "link": post["tracked_url"],
            "media_source": {"source_type": "image_base64", "content_type": "image/png",
                             "data": "<base64 of " + image_path + ">"},
        }

    def publish_live(self, post, image_path):
        token = self.env["PINTEREST_ACCESS_TOKEN"]
        board = self.env["PINTEREST_BOARD_ID"]
        with open(image_path, "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode()
        body = {
            "board_id": board,
            "title": post["title"][:100],
            "description": post["caption"][:800],
            "link": post["tracked_url"],
            "media_source": {"source_type": "image_base64",
                             "content_type": "image/png", "data": b64},
        }
        r = requests.post(f"{API}/pins", json=body,
                          headers={"Authorization": f"Bearer {token}"}, timeout=60)
        r.raise_for_status()
        return {"platform": self.platform, "post_id": post["post_id"],
                "remote_id": r.json().get("id"), "response": r.json()}
