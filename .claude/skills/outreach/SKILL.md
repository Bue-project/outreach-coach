---
name: outreach
description: Warm outreach workflow. Use when the user types /outreach, attaches a screenshot of someone to message, or asks for help drafting a first message, follow-up, or reply for someone they know. Handles ACA framework generation, channel-specific formatting that feels handwritten, SQLite contact tracking, and follow-up reminders.
---

# /outreach Skill

## Pre-flight

Check `.claude/state/user-profile.json`:
- Missing: stop, redirect to `/activate`.
- Exists but no `mindset.completed_at`: nudge to run `/mindset`.
- Both present: read profile silently, keep in working memory.

## Routing

If just `/outreach` with nothing else:
> "Alright, who are we messaging? Drop a profile screenshot, tell me about someone, or say 'check follow-ups' / 'i sent something' / 'help me list who's warm'."

1. Image or description of new person → NEW CONTACT mode
2. "list" / "show contacts" → `py -m outreach.cli list`
3. "due" / "follow-ups" / "what today" → `py -m outreach.cli due`
4. Existing contact + "I sent" / "they replied" → LOG mode
5. Existing contact + what to say next → `py -m outreach.cli show <id>`
6. "brainstorm" / "help me list who's warm" → BRAINSTORM mode

## BRAINSTORM mode

Walk through buckets: Family, Friends, School/uni, Work, Hobbies, Neighbors, Life events. Do NOT save names during brainstorming. When they pick someone, drop into NEW CONTACT mode.

Check `availability.daily_minutes` first. If low, set realistic expectations before listing.

## NEW CONTACT mode

### Step 1: Pull from input
If image: Name, Platform, Role/bio, Hooks, Handle.

### Step 2: Context
> "Cool, and how do you two know each other? And how close are you today, talk all the time, catch up now and then, or haven't spoken in ages?"

Map to tier: close / friend / acquaintance.

If not a real relationship: stop.
> "This one's a cold contact. This skill is just for people who'd recognise your name."

### Step 3: Channel (if not already known)
> "Which channel, Insta, LinkedIn, text, WhatsApp, email?"

### Step 3.5: Fresh context probe
> "Anything fresh on your end I should lean on? Fine to say 'nothing specific, just go'."

### Step 4: Draft

Read `reference/aca-framework.md`, `reference/channel-formats.md`, `reference/carnegie.md`.

Apply voice profile:
- Capitalization per channel
- Emoji per channel
- One filler word where natural
- Match typical length
- Nothing from avoid_phrases

Tier + thread matrix:

| Tier | Active thread? | Draft style |
|---|---|---|
| close | any | Skip ACA. Natural catch-up. |
| friend | yes | Pick up thread. Acknowledge + Ask. |
| friend | no | Light ACA: Acknowledge + Ask, Compliment if genuine trigger. |
| acquaintance | yes | Medium ACA. |
| acquaintance | no | Full ACA: all three required. |

Always: open with their name, no product mention, no em dashes, reads handwritten.

**Handwritten feel rules:**
- Contractions always
- Drop subject pronouns sometimes ("been meaning to message you")
- One casual filler word per message
- Imperfect punctuation, miss a comma, use "..."
- No AI words: "congratulations", "reached out", "synergy", "leveraging"
- No dramatic fragment stacking

### Step 5: Show + save

Each message in its own code block, separated by `-- new message line --`.

Save to `drafts/YYYY-MM-DD_<name>.md`. Save to SQLite:
```
py -m outreach.cli add --name "<name>" --how-known "<how>" --platform "<platform>" --handle "<handle>" --notes "<context>"
py -m outreach.cli log --contact-id <id> --direction out --channel <channel> --body "<body>" --status draft
py -m outreach.cli followup --contact-id <id> --days 3 --note "check for reply"
```

### Step 6: Hand off
Draft is in `drafts/YYYY-MM-DD_<name>.md`. Tweak, send manually, come back and log it.

## LOG mode

Ask what they sent and if there was a reply. Log outbound `--status sent`. If reply, log `--direction in --status replied`. Update stage.

Valid stages: new, messaged, replied, demo_sent, discovery_booked, closed, dead.

## Information Funnel

**"How are you?" is NOT the trigger.** Only activate when they explicitly ask "so what do you do?" after real back-and-forth.

- **Stage 1**: Outcome only, casual, no jargon. Read `reference/explaining-voice-ai.md`.
- **Stage 2**: Outcome + high-level mechanism.
- **Stage 3**: Out of scope, redirect to VAIB sales course.

## INSTAGRAM SEND mode

Trigger: "send to [name] on instagram", "ig send", "check replies", or DUE surfaces an IG contact.

1. Confirm contact + handle
2. Check `.claude/state/ig-credentials.json` or `IG_USERNAME` env var
3. Fetch profile: `py -m outreach.cli ig-fetch --handle <handle>`
4. Draft with hook, show with source, **await explicit approval**
5. Send: `py -m outreach.cli ig-send --contact-id <id> --message "<body>"`
6. Follow-up: `py -m outreach.cli followup --contact-id <id> --days 3`

Batch ig-check in groups of 3. Reply and send for each batch before moving to the next 3.

## Self-check before any first message

- [ ] Opens with their actual name
- [ ] Specific Acknowledge
- [ ] Acquaintance + no thread: has Compliment
- [ ] Has an easy Ask
- [ ] No voice AI / agency / product mention
- [ ] No "We help X do Y"
- [ ] No em dashes
- [ ] Reads handwritten
- [ ] Carnegie check: makes recipient feel important
