---
name: adopt
description: "Onboard a company/project to the marketing-kit agents: gather the business data sources, analyze website and marketing material, interview the user for what data can't answer, and generate the business context pack (.claude/docs/BUSINESS_CONTEXT.md) all agents read, including the claim register, the content pillars and the partner program for outreach. Re-run anytime to refresh. Triggers on: /marketing-kit:adopt"
---

You are onboarding this project to the marketing-kit agent suite. The agents are generic; this skill generates the **business context pack** that adapts them to this specific company — its products, audience, brand voice, proof, claims, content pillars, partner program and data. Work directly — do not delegate the writing, but you may spawn Explore agents for analyzing material.

## Step 0: Detect mode

- If `.claude/docs/BUSINESS_CONTEXT.md` does not exist → **fresh adoption** (all steps).
- If it exists → **re-adoption**: re-verify every section against the current data sources, update stale facts. Compare its `CONTRACT_VERSION` with the one in the plugin's `docs/BUSINESS_CONTEXT_TEMPLATE.md`; if the template is newer, add any new required sections (version 2: Claim Register and Content Pillars; version 3: Partner Program), built through Steps 2–4 like in a fresh adoption. A pack of version 2 keeps working for funnel and content runs; only `/marketing-kit:outreach` needs the new section. Preserve hand-written content — refresh facts, don't rewrite prose. Skip Steps 4–5 unless missing.

## Step 1: Gather the data sources

Use the AskUserQuestion tool to ask where the company's data lives (multiSelect where sensible):
- Website URL(s)
- Folders with marketing material, brand guides, testimonials, case studies (offer any plausible directories you find in the project)
- Customer feedback sources (reviews, survey exports, support logs)
- Connected tools that may be read (e.g. Google Drive, Gmail, Slack via MCP) — only ones the user names

Record every confirmed source; agents will later read ONLY listed sources.

## Step 2: Analyze the data

Spawn 1–2 Explore agents (or read directly for small material sets) over the confirmed sources; fetch the website with WebFetch. Extract with concrete quotes/paths as evidence:

- Products/offers, pricing, guarantees as actually published
- The audience the material speaks to; recurring pains, desires, objections in customer feedback
- The de-facto brand voice: language, register (Du/Sie), tone, house terminology
- Proof inventory: every testimonial, case study, number, award — with its source location
- Existing funnels/pages and channels
- Legal footers, disclaimers, regulated-claim patterns
- Effect claims as published: every statement of what the product does for a person (result, benefit, health outcome, speed, certainty), word for word, with its source location
- Recurring content themes, formats and channels, as candidates for content pillars
- The partner, affiliate or creator program as published, if one exists: every statement about pay and its basis, duration, obligations, deadlines and what a partner or their audience gets, word for word, with its source location (program page, terms, sign-up form)

## Step 3: Interview for the gaps

Compare findings against the template's REQUIRED sections. Ask the user (AskUserQuestion, batched, most critical first) ONLY what the data could not answer — e.g. positioning intent, target segment priorities, tone aspiration vs. current reality, claims that must not be made, the content pillars, who approves claims. Do not re-ask what Step 2 already established; present those as facts to confirm.

Go through the extracted effect claims with the user and ask who approves them. A claim becomes `approved` only by that person's explicit yes, never by your judgment and never because it is already published.

Ask whether the company recruits partners, creators or affiliates, or plans to. If not, the pack gets `## Partner Program` with "none". If so, ask in this order:

- Who approves offer wording and prepared answers, and who signs the messages?
- For every offer statement from Step 2 and every one the user adds: is it live for users today, since when, and who checked it on which day? A benefit that is planned, built but switched off, or only decided stays `pending`. Ask explicitly what the partner's own audience gets today; "nothing yet" is a valid answer and belongs in the pack as it is.
- Is there a fee, or commission only? Which sentence says so? Is one calculation allowed as an example?
- Every deadline and limited number, with its exact date and count.
- Who is the ideal partner and how does that show in a profile; who must never get a message (own competing offer, stance against the product's category, paid work only, a competitor's partner, dormant accounts, sensitive topics)? Write each as a rule with an id.
- Per channel: its kind and who sends there (a human by hand, or code through the platform's official interface), who may be written to there, the character limit, whether it has a subject, links per message, the platform's daily cap, the company's own ramp for the first days, the gap between two sends, and how many messages may go to one account before it answers. Numbers come from the platform's own documentation or screen; a number nobody can source is marked `<!-- VERIFY -->`.
- Where leads come from, the kind of each source, and below which share of fitting profiles a source is dropped. If the owner posts a call himself, on a job board or in a community group: its full text, as an offer entry of kind `posted call`.
- The questions partners ask back (fee, price for their audience, what their audience gets, how a sale is attributed, payout, obligations, testing first, disclosure) and the true answer to each. No answer yet means no entry; the question then goes to the approver when it comes.
- The stages after a yes: what happens on the day of an answer, how often and when a reminder goes out, what a new partner gets and must do on sign-up, whether new partners are asked to name fitting peers, what counts as an active partner.

## Step 4: Generate the context pack

Create `.claude/docs/` containing:

1. **`BUSINESS_CONTEXT.md`** — fill in the plugin's `docs/BUSINESS_CONTEXT_TEMPLATE.md` (find it in the installed plugin directory; if unavailable, reconstruct its section list: Identity, Audience, Brand Voice, Proof Library, Claim Register, Content Pillars, Partner Program, Data Sources, Channels & Traffic, Competitors & Differentiation, Legal Constraints, Reference Documents — with `CONTRACT_VERSION: 3`). Every REQUIRED section must be filled with verified facts from Steps 2–3. Link to existing brand/style docs instead of duplicating them. Claim Register: one row per effect claim with a stable `claim_id`, the exact wording and its evidence; status `pending` until approved in Step 3, a claim without evidence stays `pending`. Note the project's rule checker command there if it has one, otherwise "none". Content Pillars: one row per pillar the user confirmed, with its link target. Partner Program: one row per offer statement with a stable `offer_id`, the exact wording and, in the last column, since when it is live and who verified it on which day; an entry is `approved` only by the approver's explicit yes, and an entry without a live verification stays `pending` whatever its approval. Fit rules, sources, channels, reply reasons, prepared answers and stages as the user gave them, limits as numbers.
2. **`PROOF_LIBRARY.md`** — only if the proof inventory is too large for the table in BUSINESS_CONTEXT.md: the full library, referenced from the main file.

Everything you write must be traceable to a source or a user answer. Mark anything uncertain with `<!-- VERIFY: ... -->` and list those items in your final report.

## Step 5: Scaffold agent memory

Create empty directories (no files — memory grows organically):

```
.claude/agent-memory/{marketing-kit-funnel-planner,marketing-kit-funnel-content-creator,marketing-kit-conversion-reviewer,marketing-kit-copy-editor,marketing-kit-headline-reviewer,marketing-kit-content-planner,marketing-kit-script-writer,marketing-kit-edit-director,marketing-kit-channel-copywriter,marketing-kit-performance-analyst,marketing-kit-idea-scout,marketing-kit-outreach-planner,marketing-kit-outreach-writer}/
```

The claim-checker, the run-evaluator, the feedback-reader and the profile-reader have no memory on purpose: the first two are measuring instruments, the readers have no tools.

If the directories already exist, leave them completely untouched.

## Step 6: Register the marketplace in project settings

Merge into `.claude/settings.json` (create if missing, preserve existing keys):

```json
{
  "extraKnownMarketplaces": {
    "marketing-agent-kit": {
      "source": { "source": "github", "repo": "MakeNative/marketing-agent-kit" }
    }
  }
}
```

## Step 7: Report

Present to the user:
- The confirmed data sources and what each contributed
- Files created/updated (context pack, settings)
- Every `<!-- VERIFY: ... -->` item that needs their confirmation
- Any REQUIRED section you could not fill (e.g. no proof material exists yet) — with a recommendation
- Every claim still `pending`: it cannot appear in content until the approver says yes
- Every offer entry that is `pending` or has no live verification: no outreach message can use it. Name above all a missing answer to "what does the partner's audience get"
- Reminder: `/marketing-kit:funnel <product/goal>` and `/marketing-kit:content <goal/period>` are now ready to run, and `/marketing-kit:outreach <goal/period>` once the Partner Program section holds a live offer entry, a fit rule and a channel with its limits

Do NOT commit anything — the user reviews and commits.
