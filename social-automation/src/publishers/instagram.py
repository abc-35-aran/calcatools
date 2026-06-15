"""Instagram publisher (Instagram Graph API, Business/Creator account).

Instagram's API requires the image to be reachable at a PUBLIC URL (it does
not accept direct file uploads), so live mode needs the rendered images hosted
somewhere public and a base URL provided.

Live mode env:
  IG_USER_ID, IG_ACCESS_TOKEN, PUBLIC_IMAGE_BASE_URL
Flow: POST /{ig-user}/media (container) -> POST /{ig-user}/media_publish.
"""
import os

import requests

from .base import BasePublisher

GRAPH = "https://graph.facebook.com/v19.0"


class InstagramPublisher(BasePublisher):
    platform = "instagram"
    required_env = ["IG_USER_ID", "IG_ACCESS_TOKEN", "PUBLIC_IMAGE_BASE_URL"]

    def _public_url(self, image_path):
        base = self.env["PUBLIC_IMAGE_BASE_URL"].rstrip("/")
        return f"{base}/{os.path.basename(image_path)}"

    def describe_call(self, post, image_path):
        return {
            "step_1": f"POST {GRAPH}/<IG_USER_ID>/media",
            "image_url": "<PUBLIC_IMAGE_BASE_URL>/" + os.path.basename(image_path),
            "caption": post["caption"][:120] + "…",
            "step_2": f"POST {GRAPH}/<IG_USER_ID>/media_publish (creation_id)",
            "note": "IG requires a publicly hosted image URL; story variant uses media_type=STORIES",
        }

    def publish_live(self, post, image_path):
        ig = self.env["IG_USER_ID"]
        token = self.env["IG_ACCESS_TOKEN"]
        params = {
            "image_url": self._public_url(image_path),
            "caption": post["caption"],
            "access_token": token,
        }
        if post.get("variant") == "story":
            params["media_type"] = "STORIES"
            params.pop("caption", None)
        c = requests.post(f"{GRAPH}/{ig}/media", data=params, timeout=60)
        c.raise_for_status()
        creation_id = c.json()["id"]
        p = requests.post(f"{GRAPH}/{ig}/media_publish",
                          data={"creation_id": creation_id, "access_token": token},
                          timeout=60)
        p.raise_for_status()
        return {"platform": self.platform, "post_id": post["post_id"],
                "remote_id": p.json().get("id"), "response": p.json()}
