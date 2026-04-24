"""WhatsApp Web automation via Playwright connecting to a running Edge instance."""
from __future__ import annotations
import json
import os
import random
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

EDGE_USER_DATA = Path(os.environ.get("USERPROFILE", "C:/Users/HP")) / "AppData/Local/Microsoft/Edge/User Data"
CURSORS_PATH = Path(__file__).parent / ".claude/state/wa-thread-cursors.json"
DEBUG_PORT = 9222


def _ensure_playwright():
    try:
        from playwright.sync_api import sync_playwright
        return sync_playwright
    except ImportError:
        print("Installing playwright...", file=sys.stderr)
        subprocess.run([sys.executable, "-m", "pip", "install", "playwright"], check=True)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        from playwright.sync_api import sync_playwright
        return sync_playwright


def _find_edge() -> str:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    raise RuntimeError("Microsoft Edge not found. Install Edge and retry.")


def _edge_debug_port_open() -> bool:
    import urllib.request
    try:
        urllib.request.urlopen(f"http://localhost:{DEBUG_PORT}/json/version", timeout=2)
        return True
    except Exception:
        return False


def _launch_edge_for_automation():
    if _edge_debug_port_open():
        return
    subprocess.run("taskkill //F //IM msedge.exe //T", shell=True, capture_output=True)
    time.sleep(1)
    edge = _find_edge()
    subprocess.Popen([
        edge,
        f"--remote-debugging-port={DEBUG_PORT}",
        f"--user-data-dir={EDGE_USER_DATA}",
        "--profile-directory=Default",
        "https://web.whatsapp.com",
    ])
    for _ in range(30):
        time.sleep(1)
        if _edge_debug_port_open():
            return
    raise RuntimeError("Edge didn't open its debug port in time. Retry.")


def _get_page():
    _launch_edge_for_automation()
    sync_playwright = _ensure_playwright()
    pw = sync_playwright().start()
    browser = pw.chromium.connect_over_cdp(f"http://localhost:{DEBUG_PORT}")
    ctx = browser.contexts[0]
    page = None
    for p in ctx.pages:
        if "whatsapp.com" in p.url:
            page = p
            break
    if page is None:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.bring_to_front()
    if page.query_selector('[data-testid="chat-list-search-container"]'):
        return page, pw
    if "whatsapp.com" not in page.url or "post_logout" in page.url:
        page.goto("https://web.whatsapp.com", wait_until="load", timeout=60000)
    try:
        use_here = page.locator('text="Use here"').first
        use_here.wait_for(timeout=5000)
        use_here.click()
        time.sleep(2)
    except Exception:
        pass
    try:
        page.wait_for_selector('[data-testid="wa-web-loading-screen"]', timeout=120000, state="hidden")
    except Exception:
        pass
    page.wait_for_selector(
        '[data-testid="chat-list-search-container"], [data-testid="qr-container"]',
        timeout=30000,
    )
    if page.query_selector('[data-testid="qr-container"]'):
        print("\nWhatsApp Web needs authentication.", file=sys.stderr)
        print("Scan the QR code in the Edge window, then press Enter here...", file=sys.stderr)
        input()
    return page, pw


def _open_chat(page, contact_name: str):
    page.keyboard.press("Escape")
    time.sleep(0.5)
    page.wait_for_selector('[data-testid="chat-list-search-container"]', timeout=15000)
    search = (
        page.query_selector('[data-testid="chat-list-search-container"] input')
        or page.query_selector('[data-testid="chat-list-search-container"] [role="textbox"]')
    )
    if not search:
        raise RuntimeError("Could not find WhatsApp search input")
    search.click()
    page.keyboard.press("Control+A")
    page.keyboard.press("Delete")
    time.sleep(random.uniform(0.5, 1))
    page.keyboard.type(contact_name, delay=random.randint(50, 120))
    page.wait_for_selector('[data-testid="cell-frame-container"]', timeout=10000)
    time.sleep(random.uniform(1, 2))
    page.locator('[data-testid="cell-frame-container"]').first.click()


def send_message(contact_name: str, message: str) -> bool:
    page, pw = _get_page()
    try:
        _open_chat(page, contact_name)
        page.wait_for_selector('[data-testid="conversation-compose-box-input"]', timeout=10000)
        time.sleep(random.uniform(5, 12))
        compose = page.query_selector('[data-testid="conversation-compose-box-input"]')
        compose.click()
        page.keyboard.type(message, delay=random.randint(50, 150))
        time.sleep(random.uniform(1, 2))
        page.keyboard.press("Enter")
        time.sleep(2)
        return True
    finally:
        pw.stop()


def fetch_messages(contact_name: str) -> list[dict]:
    cursors = json.loads(CURSORS_PATH.read_text()) if CURSORS_PATH.exists() else {}
    last_seen = cursors.get(contact_name) or (
        datetime.utcnow() - timedelta(days=7)
    ).strftime("%Y-%m-%dT%H:%M:%S")
    page, pw = _get_page()
    try:
        _open_chat(page, contact_name)
        page.wait_for_selector('[data-testid="msg-container"]', timeout=15000)
        time.sleep(random.uniform(2, 4))
        new_messages = []
        containers = page.locator('.message-in .copyable-text[data-pre-plain-text]').all()
        for el in containers:
            pre_text = el.get_attribute("data-pre-plain-text") or ""
            match = re.search(r'\[(\d{1,2}:\d{2}\s*[AP]M,\s*\d{1,2}/\d{1,2}/\d{4})\]', pre_text)
            if not match:
                continue
            try:
                ts = datetime.strptime(match.group(1).strip(), "%I:%M %p, %m/%d/%Y").isoformat()
            except ValueError:
                continue
            if ts <= last_seen:
                continue
            body = el.locator('span.selectable-text').first.inner_text()
            if not body.strip():
                continue
            new_messages.append({"direction": "in", "body": body, "timestamp": ts})
        latest_ts = max((m["timestamp"] for m in new_messages), default=last_seen)
        cursors[contact_name] = latest_ts
        CURSORS_PATH.write_text(json.dumps(cursors, indent=2))
        return new_messages
    finally:
        pw.stop()
