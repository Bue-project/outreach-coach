---
name: mindset
description: Mindset lock-in for VAIB warm outreach. Use when the user types /mindset. Runs a guided back-and-forth covering the 3 mindset breaks and 3 pressure-test scenarios, pushing back on off-doctrine answers until the student's own words align with the method. Saves completion to .claude/state/user-profile.json so the daily accountability hook can stop nudging. Also use if they say "redo mindset", "re-lock mindset", or "I need to go through the mindset again".
---

# /mindset Skill

Guide them through the three core mindset breaks and three pressure-test scenarios. Push back when their answer is off-doctrine. The goal is for the student to hear themselves say the right thing in their own words.

## Hard rules
- Polished casual sentence case in your messages. Not lowercase.
- Do NOT proceed if `.claude/state/user-profile.json` doesn't exist. Redirect to `/activate`.
- Do NOT push back more than TWICE on any single question.
- Do NOT use em dashes.

## Pre-flight
Read `.claude/state/user-profile.json`. If missing, stop.

If `mindset.completed_at` already exists:
> "Looks like you already locked in your mindset on [date]. Want to (1) see what you saved, (2) redo one section, or (3) rebuild from scratch?"

## The intro
> "Alright [first_name]. Mindset is the biggest blocker in warm outreach. We're going to talk through three mental shifts most people get wrong, plus a couple of scenarios. Ready?"

## Mindset 1, targets
**Ask**: "In warm outreach, who do you think you should be messaging?"

Aligned: "anyone who knows my name", "friends, family, coworkers, not just business owners".

Off-doctrine counters:
- "Business owners": "That's a cold-outreach framing. In warm there's no target market. Your mum's friend isn't in any niche, but she might have a son who runs a clinic. The goal is referrals from anyone you know."
- "Only close people": "Anyone who'd recognize your first name counts, even the old coworker you haven't spoken to in 3 years."
- "People who need what I'm selling": "Nobody needs voice AI, they might know someone who does. The target isn't the buyer, it's the bridge."

## Mindset 2, selling
**Ask**: "In message one, are you trying to sell anyone anything? What's the real goal?"

Aligned: "not selling", "catchup", "building goodwill", "getting to a referral".

Off-doctrine counters:
- "Get them on a call" / "show the demo": "No pitching mode, anywhere, ever. The only two legit moves are showing off what you do WHEN THEY ASK, and asking for a referral later."
- "Get them interested": "Even that's one step too far. You're catching up. Interest happens organically later."

## Mindset 3, hardest
**Ask**: "What's the hardest part of all this?"

Aligned: "pressing send", "awkward", "doing the volume".

Off-doctrine counters:
- "Figuring out what to write": "83% of people say the real blocker is the awkwardness of sending. I help with drafts, but pressing send is still on you."
- "Picking the right person": "Just pick someone. The friction is in your head."
- "Finding time": "100 messages at 2 min each is less than 4 hours. Would blocking time actually solve it, or is there still something underneath?"

## Three pressure-test scenarios

**Scenario 1:** "You send the demo to a close friend. Three days pass. Nothing. What do you do?"
Aligned: don't chase, follow up about something else in 3-5 days.
Counter: "Silence isn't rejection. Chasing makes the demo the center of the friendship. Send a normal catchup message about something else entirely."

**Scenario 2:** "Someone replies to message one with 'hey, been ages, how are you?' and you're tempted to say 'good, I've been working on AI voice stuff, know anyone who'd be interested?' What's wrong with that?"
Aligned: too early, skips the conversation.
Counter: "Have the catchup first, build goodwill. What could you say instead?"

**Scenario 3:** "Your old coworker now runs his own voice-AI agency. He's on your LinkedIn. Do you message him the same way?"
Aligned: not a referral source, treat as peer.
Counter: "He's taking any voice AI leads himself. Different-vertical agency owners (marketing, dev) are great referral sources. Same-vertical peers are just colleagues."

## Tips after scenarios
- No emotionally heavy messages
- No tech jargon unless they know it
- Keep messages short
- Keep questions easy and open-ended

## Saving

Show summary, await confirmation, then update `.claude/state/user-profile.json`:

```json
"mindset": {
  "completed_at": "YYYY-MM-DD",
  "targets": "...",
  "selling": "...",
  "hardest": "...",
  "scenarios": {
    "silent_close_friend": "...",
    "direct_ask_too_early": "...",
    "same_vertical_peer": "..."
  }
}
```

## Hand off
> "Saved. When you're ready, type `/outreach` and let's start drafting our first messages."
