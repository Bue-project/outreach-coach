"""Instagram send + profile-fetch helpers using instagrapi."""
from __future__ import annotations
import json
import os
import random
import time
from datetime import datetime, timedelta
from pathlib import Path

SESSION_PATH = Path(__file__).parent / ".claude/state/ig-session.json"
CURSORS_PATH = Path(__file__).parent / ".claude/state/ig-thread-cursors.json"
CREDS_PATH = Path(__file__).parent / ".claude/state/ig-credentials.json"


def _patch_instagrapi():
    try:
        from instagrapi import types as ig_types
        from typing import Optional
        field = ig_types.MediaXma.model_fields.get("video_url")
        if field is not None:
            field.annotation = Optional[str]
            field.metadata = []
            ig_types.MediaXma.model_rebuild(force=True)
    except Exception:
        pass


def _load_stored_creds() -> dict:
    if CREDS_PATH.exists():
        return json.loads(CREDS_PATH.read_text())
    return {}


def _credentials() -> tuple[str, str]:
    u = os.environ.get("IG_USERNAME") or _load_stored_creds().get("username", "")
    p = os.environ.get("IG_PASSWORD") or _load_stored_creds().get("password", "")
    if not u or not p:
        raise RuntimeError(
            "Instagram credentials not found. Set IG_USERNAME / IG_PASSWORD env vars "
            "or store them in .claude/state/ig-credentials.json."
        )
    return u, p


def get_client():
    _patch_instagrapi()
    from instagrapi import Client
    u, p = _credentials()
    cl = Client()
    cl.delay_range = [3, 8]
    if SESSION_PATH.exists():
        cl.load_settings(SESSION_PATH)
    cl.login(u, p)
    SESSION_PATH.parent.mkdir(parents=True, exist_ok=True)
    cl.dump_settings(SESSION_PATH)
    return cl


def fetch_profile(handle: str) -> dict:
    cl = get_client()
    handle = handle.lstrip("@")
    user = cl.user_info_by_username(handle)
    time.sleep(random.uniform(3, 8))
    posts = []
    if not user.is_private:
        for m in cl.user_medias(user.pk, amount=5):
            posts.append({
                "type": str(m.media_type),
                "caption": (m.caption_text or "")[:300],
                "timestamp": m.taken_at.isoformat() if m.taken_at else "",
                "like_count": m.like_count,
            })
    return {
        "username": user.username,
        "full_name": user.full_name,
        "biography": user.biography or "",
        "is_private": user.is_private,
        "recent_posts": posts,
    }


def send_dm(handle: str, message: str) -> bool:
    cl = get_client()
    user = cl.user_info_by_username(handle.lstrip("@"))
    time.sleep(random.uniform(5, 12))
    cl.direct_send(message, user_ids=[user.pk])
    return True


def fetch_thread(handle: str) -> list[dict]:
    cl = get_client()
    handle_clean = handle.lstrip("@")
    user = cl.user_info_by_username(handle_clean)

    target_thread = None
    for t in cl.direct_threads(amount=20):
        for u in t.users:
            if u.pk == user.pk:
                target_thread = t
                break
        if target_thread:
            break

    if not target_thread:
        return []

    cursors = json.loads(CURSORS_PATH.read_text()) if CURSORS_PATH.exists() else {}
    last_seen = cursors.get(handle_clean) or (
        datetime.utcnow() - timedelta(days=7)
    ).strftime("%Y-%m-%dT%H:%M:%S")

    try:
        raw_messages = cl.direct_messages(target_thread.id, amount=20)
    except Exception:
        raw_messages = target_thread.messages or []

    new_messages = []
    for msg in raw_messages:
        try:
            ts = msg.timestamp.isoformat() if msg.timestamp else ""
        except Exception:
            continue
        if ts <= last_seen:
            continue
        if msg.user_id == user.pk and (msg.text or "").strip():
            new_messages.append({"direction": "in", "body": msg.text, "timestamp": ts})

    latest_ts = max((m["timestamp"] for m in new_messages), default=last_seen)
    cursors[handle_clean] = latest_ts
    CURSORS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CURSORS_PATH.write_text(json.dumps(cursors, indent=2))

    if new_messages:
        try:
            cl.direct_thread_seen(target_thread.id)
        except Exception:
            pass

    return new_messages
