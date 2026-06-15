"""
Publisher base class.

By design the engine is SAFE BY DEFAULT: with no API tokens configured, every
publisher runs in dry-run mode and writes the exact intended API payload to
out/queue/ instead of posting. Drop the platform tokens into .env (see
.env.example) to flip a network to live.

Each concrete publisher implements `publish_live(post, image_path)`.
"""
import json
import os
import time

# src/publishers/base.py -> three levels up is the package root.
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QUEUE_DIR = os.path.join(ROOT, "out", "queue")


class PublishResult(dict):
    pass


class BasePublisher:
    platform = "base"
    required_env = []          # env vars that must all be present for live mode

    def __init__(self, env=None):
        self.env = env or os.environ
        self.live = all(self.env.get(k) for k in self.required_env)

    def status(self):
        return "LIVE" if self.live else "dry-run"

    # ---- public entry point ----
    def publish(self, post, image_path):
        if self.live:
            try:
                res = self.publish_live(post, image_path)
                res.setdefault("mode", "live")
                res.setdefault("ok", True)
                return PublishResult(res)
            except Exception as e:  # never crash the batch on one bad post
                return PublishResult(ok=False, mode="live", platform=self.platform,
                                     post_id=post["post_id"], error=str(e))
        return self._dry(post, image_path)

    def _dry(self, post, image_path):
        os.makedirs(QUEUE_DIR, exist_ok=True)
        payload = {
            "ok": True,
            "mode": "dry-run",
            "platform": self.platform,
            "post_id": post["post_id"],
            "scheduled_for": post["datetime_local"],
            "intended_api_call": self.describe_call(post, image_path),
        }
        path = os.path.join(QUEUE_DIR, f"{post['date']}_{post['post_id']}_{self.platform}.json")
        json.dump({**post, "image": image_path, "publish": payload},
                  open(path, "w"), indent=2, ensure_ascii=False)
        payload["queue_file"] = path
        return PublishResult(payload)

    # ---- to override ----
    def publish_live(self, post, image_path):
        raise NotImplementedError

    def describe_call(self, post, image_path):
        """Human-readable description of what live mode WOULD send."""
        return {"note": "no live adapter", "image": image_path,
                "caption_preview": post["caption"][:80]}
