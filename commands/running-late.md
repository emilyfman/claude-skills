---
description: Send a "running late" heads-up to attendees of your next meeting today
---

You are executing the "running late" automation. Follow these steps exactly and in order.

## Arguments
The user may have provided context after the command (e.g. "10 minutes, back to back calls"). That context is: $ARGUMENTS

If $ARGUMENTS is empty or just whitespace, use a generic message. Otherwise weave the context naturally into the email body.

## Step 1 — Get current date and time
Note the current local date and time. You'll need this to find meetings that haven't started yet today.

## Step 2 — Fetch today's calendar
Use the Google Calendar MCP tools to list today's calendar events. Authenticate if needed. Retrieve all events for today.

## Step 3 — Find the next upcoming meeting
From the list of today's events, find the first event whose start time is *after* right now. This is the target meeting.

- If no such event exists today, tell the user: "No more meetings found on your calendar for today." and stop — do not send any email.
- If the event has no attendees, tell the user and stop.

## Step 4 — Filter attendees
Extract all attendee email addresses from the event. Remove:
- Any email ending in `@primary.vc` (internal colleagues)
- The authenticated user's own email address

If the filtered list is empty, tell the user: "All attendees on this meeting are internal (@primary.vc). No external recipients to notify." Then ask if they'd like to send to internal attendees anyway. If yes, use the full attendee list (still excluding yourself). If no, stop.

## Step 5 — Draft the email
Compose a short, warm, professional email:

- **Subject:** `Running a few minutes late — [Meeting Title]`
- **Body:** 
  - Brief apology — your current meeting is running over
  - If $ARGUMENTS provided: naturally incorporate the context (e.g. "I'm about 10 minutes out" or the reason given)
  - If no $ARGUMENTS: use a generic "should be just a few minutes"
  - Let them know you're on your way / will join shortly
  - Keep it under 4 sentences. No fluff. Sign off with just your first name.

## Step 6 — Show the draft and ask for confirmation
Display the following to the user clearly:

```
To: [list of recipient emails]
Subject: [subject line]

[full email body]
```

Then ask: "Send this email? (yes to send / no to cancel)"

Do NOT send anything yet.

## Step 7 — Send or cancel
- If the user confirms: use the Gmail MCP tools to send the email to the filtered recipients. Authenticate if needed. Confirm to the user once sent: "Sent to [names/emails]."
- If the user cancels: say "Cancelled — no email sent." and stop.
