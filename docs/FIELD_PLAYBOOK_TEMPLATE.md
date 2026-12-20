# Field playbooks

`/marketing-kit:outreach-field` runs four agents that carry no brand and no platform in their own text. Everything specific lives in playbooks under `marketing/outreach/field/playbooks/` in your project: one per role and source or channel. Write each one from a run you did by hand, with real addresses and scripts that worked, and change it the minute something on the platform changes. An agent that finds a playbook wrong stops and says so; it does not improvise.

Keep a playbook short enough to read in two minutes. It is read at the start of every run.

---

## `scout-<source>.md` (for `lead-scout`)

```markdown
# Find names in <source>

## Limits of this source
- The browser to use and how to tell it is the right one
- Which pages may be opened; what must never be clicked (send, save, invite, paid or AI search, terms)

## A search
- The address with its parameters (country, language, size, activity, keyword), in one line
- How long to wait, and the pause between two searches
- The script that reads the result list, and what to strip from its output

## Duplicates
- The command that tells which names are new

## Keep rule
- Keep: <words in a name that point to the programme's topic>
- Drop: <coach, shop, brand, …>
- Size and activity limits

## Names log
- Path and the line format: time | keyword | market | seen | new | kept: names

## What ran dry
- Keywords and markets that brought nothing, with the date
```

## `read-<channel>.md` (for `lead-reader`)

```markdown
# Read profiles and prepare drafts for <channel>

## Reading a profile
- The address pattern; the script that returns bio, counts and newest posts; what to strip
- The pace: profiles per batch, pause

## Fit, in its sharpest current form
- A needs at least one of these signals: <…>
- Not enough alone: <…>
- Drop: <…>, including people who speak against what the product does
- Unclear: <…>
(The rules themselves stand in the pack. Here stand the signals, with the date and the lead that taught each one.)

## The draft
- The draft tool and its arguments; what it refuses
- Versions and how they alternate; which languages have which versions
- Rules for the opening sentence, with two openings that got an answer

## Storing a verdict
- The commands for A, drop and unclear
- How to tell that a row is already handled

## Approval (for `lead-writer`)
- The tool that lists waiting drafts with proposal and proof, and its commands to approve, rewrite and reject
- The form of address of each released text, per language; greetings the template cannot inflect
- The writer's log

## Reading log
- Path and the line format
```

## `send-<channel>.md` (for `outreach-sender`)

```markdown
# Send first messages on <channel>

## Released text versions
| Version | Languages | Released by | Date | Their words |
|---|---|---|---|---|

## Numbers
- Cap per day on the platform, the day's target, the minimum gap, the character limit

## Before sending
- The query that lists approved, unsent drafts; nothing else is sent
- The preparation tool that returns handle, version, length, checksum and the text to type unchanged
- Whether a short re-read of the profile is asked for, and what it checks

## Sending, step by step
- Step A (open the conversation): the actions and scripts, with the checks that stop the batch:
  the conversation belongs to exactly this account; it holds no earlier message
- Step B (type and send): the text as one paragraph, the exact-length check, the key that sends,
  the script that verifies the send and looks for a notice
- What each error means and what to do: no message button, no partnership route, conversation not empty, wrong length

## Recording
- The command that records a send in the lead ledger; the send log and its line format

## Stop rules of this platform
- Words that mean stop: <try again later, restricted, unusual activity, …>
- What counts as "the route is missing"

## Seen on this platform
- Facts measured in a run, with the date: selectors, dialogs, coordinates
```
