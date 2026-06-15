"""Facebook Page publisher (Graph API). Uploads the image directly as a Page
photo with the caption — no external image hosting required.

Live mode env:
  FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN   (a long-lived Page access token)
"""
import requests

from .base import BasePublisher

GRAPH = "https://graph.facebook.com/v19.0"


class FacebookPublisher(BasePublisher):
    platform = "facebook"
    required_env = ["FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN"]

    def describe_call(self, post, image_path):
        return {
            "endpoint": f"POST {GRAPH}/<FB_PAGE_ID>/photos",
            "multipart_file": image_path,
            "params": {"caption": post["caption"], "published": True},
        }

    def publish_live(self, post, image_path):
        page = self.env["FB_PAGE_ID"]
        token = self.env["FB_PAGE_ACCESS_TOKEN"]
        with open(image_path, "rb") as fh:
            r = requests.post(
                f"{GRAPH}/{page}/photos",
                data={"caption": post["caption"], "access_token": token},
                files={"source": fh},
                timeout=60,
            )
        r.raise_for_status()
        data = r.json()
        return {"platform": self.platform, "post_id": post["post_id"],
                "remote_id": data.get("post_id") or data.get("id"), "response": data}
