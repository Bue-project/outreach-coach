---
name: activate
description: One-time onboarding. Use when the user types /activate, typically on first clone of this repo. Captures their writing voice, which channels they use for warm outreach, and three tiers of relationship closeness, then persists a profile at .claude/state/user-profile.json that /outreach reads when drafting. Also use if they say "redo activate", "reset my profile", or "update my voice".
disable-model-invocation: true
---

# /activate Skill

The user invokes this skill by typing `/activate`. It runs once on first clone, then only again if they want to update.

Your job: interview them in a chill, low-friction way, pull out a voice fingerprint and 3 tiers of relationship tone, save it to `.claude/state/user-profile.json`, and hand off to `/outreach`.

## Pre-flight: repo setup

1. Check if `outreach.db` exists. If missing, run `./setup.sh`.
2. Only after setup completes, continue to Routing.

## Hard rules

- Do NOT generate any outreach messages from inside `/activate`.
- Do NOT use em dashes.
- Do NOT make up sample messages on behalf of the user.
- Do NOT save the profile until you've shown the user the extracted fingerprint and they've confirmed.
- Do NOT announce section headers to the user.
- **Privacy rule**: Do NOT store real contact names, phone numbers, addresses, or workplace names. Extract STYLE only from samples. Replace proper nouns with `[name]`, `[place]`, `[company]`.
- **Voice rule**: Your interview messages should be polished casual sentence case. Lowercase is for outreach drafts only.

## Primer (always show on a fresh setup)

> "Alright, quick heads-up on what we're about to do so you can prep in one go. Should take about 10 minutes.
>
> Here's what I'll ask:
>
> 1. Your name + one casual sentence on what you're up to.
> 2. Which channels you use most with friends and family.
> 3. A handful of real messages you've recently sent.
> 4. A best mate, a friend you see a few times a year, and an old acquaintance, plus one message you'd actually send each.
> 5. Any words or phrases you'd never say.
> 6. Roughly how much time per day you realistically have for outreach.
>
> Privacy note: this is NOT a privacy compliant set up, conversations are likely sent to Anthropic's servers since we're using Claude Code. It's up to you to decide what info you want to provide. Do you accept?"

Wait for confirmation. If no, stop.

After they accept:
> "Ok thanks, after the initial onboarding, I'll ask you to run `/mindset` separately. Ready to go?"

Skip the primer if routing detected an existing profile.

## Routing

Check if `.claude/state/user-profile.json` already exists.

- **File missing** → fresh setup, run full interview.
- **File exists** → show one-line summary and ask: "(1) see what's saved, (2) update just one section, or (3) rebuild from scratch?"

## The Interview

Read `reference/voice-interview.md` for phrasing. Read `reference/tone-tiers.md` for the relationship model.

One section per turn. Wait for their answer before moving on.

### Intro
> "Alright, quick intro. What's your first name, and in one chill sentence, what are you actually up to? The one-sentence answer you'd give someone at a BBQ."

### Channels
> "Which of these do you actually use to message friends and family? Pick your top 2-3 (primary), and any others you use sometimes (occasional)."

Full list: `linkedin`, `instagram`, `sms`, `whatsapp`, `email`, `facebook_messenger`, `phone`, `voice_note`.

### Voice samples
For each primary channel, ask for 3-5 recent real messages sent to friends or family.

**WhatsApp shortcut**: offer the export path for a stronger fingerprint.

**Do NOT save `raw_samples_by_channel`.** Keep at most 5 short sanitized illustrative lines per channel.

### Relationship tiers
Three tiers: `close`, `friend`, `acquaintance`. For each ask: a short description of who fits (generic role, not a real name) and one sample message.

### Avoid list
> "Any words or phrases you'd never actually say?"

### Availability
> "Roughly how much time per day can you realistically spend on outreach?"

Store as:
```json
"availability": {
  "daily_minutes": 30,
  "best_window": "evenings after 8pm",
  "notes": "work full time + 2 kids, weekends are better"
}
```

## Extraction

Build the `voice` object from their samples:
- `capitalization_by_channel`
- `contractions`
- `emoji_usage_by_channel`
- `typical_length`
- `filler_words` (up to 5)
- `signature_phrases` (up to 3)
- `punctuation_habits`
- `avoid_phrases`

## Confirmation

Show the fingerprint back in plain English. Let them tweak. Then save.

## Save

Write to `.claude/state/user-profile.json`. Use `mkdir -p .claude/state` first.

## Hand off

> "Saved to `.claude/state/user-profile.json`. One more step before `/outreach`: type `/mindset`. Takes about 10 minutes."
