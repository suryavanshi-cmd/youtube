"""Publisher agent: uploads scheduled jobs through official platform APIs only.

Gates, all required:
  1. config publishing_enabled is true
  2. the channel is enabled
  3. the job was approved by a person and has reserved slots (state `scheduled`)
  4. non-private visibility needs approve_publish
Uploads are idempotent: a platform that already has an id is skipped.
"""
from __future__ import annotations

import os
from pathlib import Path

from ..core.base import Agent, AgentResult, Context, GateError
from ..core.config import channel_by_id
from . import youtube


def _youtube(job: dict, ctx: Context, channel: dict) -> str:
    brief = job["brief"]
    status = youtube.build_status(ctx.options.get("privacy", "private"), brief["made_for_kids"],
                                  ctx.options.get("publish_at"), ctx.options.get("approve_publish", False))
    youtube._load_env()
    token_env = f"{channel['secret_prefix']}_YOUTUBE_TOKEN_JSON"
    legacy = bool(channel.get("legacy_token"))
    if legacy and not os.getenv(token_env):
        token_env = "YOUTUBE_TOKEN_JSON"  # same token as upload.py
    creds = youtube.get_credentials(token_env=token_env, allow_local_files=legacy)
    description = brief["description"]
    if brief.get("synthetic_disclosure"):
        description += "\n\n" + brief["synthetic_disclosure"]
    return youtube.upload_video(Path(job["artifacts"]["video"]), brief["title"], description,
                                brief.get("tags", []), str(brief.get("category", "22")), status, creds)


def _instagram(job: dict, ctx: Context, channel: dict) -> str:
    raise GateError("Instagram publishing is not built yet (needs a hosted video URL and the Graph API container flow)")


ADAPTERS = {"youtube": _youtube, "instagram": _instagram}


class PublisherAgent(Agent):
    name = "publisher"
    requires = "scheduled"
    produces = "published"
    fails_to = "publish_failed"

    def run(self, job: dict, ctx: Context) -> AgentResult:
        channel = channel_by_id(ctx.cfg, job["channel"])
        if not ctx.cfg["publishing_enabled"]:
            raise GateError("Publishing is disabled in config/channels.json")
        if not channel["enabled"]:
            raise GateError(f"Channel {channel['id']} is disabled")
        review = job["artifacts"].get("review", {})
        if review.get("decision") != "approved":
            raise GateError("No human approval on record")
        platforms = job["artifacts"]["schedule"]["platforms"]
        done = dict(job["artifacts"].get("published", {}))
        if ctx.options.get("dry_run"):
            return AgentResult(True, {"dry_run": [p for p in platforms if p not in done]}, ["dry run: nothing uploaded"])
        for platform in platforms:
            if platform in done:
                continue
            done[platform] = ADAPTERS[platform](job, ctx, channel)
            ctx.store.add_artifacts(job["id"], {"published": done})  # persist after each platform
        return AgentResult(True, {"published": done})
