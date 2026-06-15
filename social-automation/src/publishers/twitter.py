"""X / Twitter publisher (API v2 + v1.1 media upload).

Live posting on X needs a project with at least the Basic tier and OAuth 1.0a
user-context keys. Media is uploaded via v1.1 (multipart), then referenced in
the v2 create-tweet call.

Live mode env:
  X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET
"""
from .base import BasePublisher

UPLOAD = "https://upload.twitter.com/1.1/media/upload.json"
TWEETS = "https://api.twitter.com/2/tweets"


class TwitterPublisher(BasePublisher):
    platform = "twitter"
    required_env = ["X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET"]

    def describe_call(self, post, image_path):
        return {
            "step_1": f"POST {UPLOAD} (multipart media)",
            "media_file": image_path,
            "step_2": f"POST {TWEETS}",
            "body": {"text": post["caption"][:120] + "…", "media": {"media_ids": ["<id>"]}},
        }

    def publish_live(self, post, image_path):
        # Uses requests-oauthlib for OAuth1; imported lazily so dry-run needs no deps.
        from requests_oauthlib import OAuth1Session
        oauth = OAuth1Session(
            self.env["X_API_KEY"], self.env["X_API_SECRET"],
            self.env["X_ACCESS_TOKEN"], self.env["X_ACCESS_SECRET"],
        )
        with open(image_path, "rb") as fh:
            up = oauth.post(UPLOAD, files={"media": fh}, timeout=60)
        up.raise_for_status()
        media_id = up.json()["media_id_string"]
        body = {"text": post["caption"], "media": {"media_ids": [media_id]}}
        tw = oauth.post(TWEETS, json=body, timeout=60)
        tw.raise_for_status()
        data = tw.json()
        return {"platform": self.platform, "post_id": post["post_id"],
                "remote_id": data.get("data", {}).get("id"), "response": data}
