# marketing-agent-kit

> **Kurz auf Deutsch:** Agenten-Pipeline für Marketing-Inhalte, angefangen bei
> Website-Funnels. Der Plan wird geschrieben und von dir freigegeben, **bevor** der erste
> Text existiert; danach laufen drei Qualitäts-Gates, die nicht optional sind. Produktfakten
> werden nie erfunden — sie stammen aus dem Kontext-Pack des Unternehmens oder gehen als
> markierte Rückfrage raus. Dazu kommt eine Content-Abteilung: neun Agenten vom Redaktionsplan
> bis zur Veröffentlichungsvorbereitung, mit Claim-Register, blockierender Prüfung und
> menschlicher Freigabe je Beitrag. Sie laufen im Workflow-Skill oder headless über `claude -p`.
> Neu ist die Partner-Ansprache: drei Agenten, die Profile gegen feste Passungsregeln lesen,
> Nachrichten nur aus dem freigegebenen Angebotsregister schreiben und jede Antwort mit ihrem
> Grund festhalten, bevor mehr rausgeht. Gesendet wird nie von einem Agenten.
> Der Rest dieses READMEs ist auf Englisch.

A [Claude Code plugin](https://code.claude.com/docs/en/plugins) providing a multi-agent pipeline for high-converting marketing content: website funnels, a permanent content department and partner outreach. One shared, versioned agent setup with per-project agent memory. Sibling of [mobile-agent-kit](https://github.com/MakeNative/mobile-agent-kit), same conventions.

## What's inside

**40 agents** (`agents/`), five for funnels:

| Agent | Role |
|---|---|
| `funnel-planner` | Audience/offer intake + funnel strategy: stages, page list, per-page job, core message and CTA — the plan is the contract |
| `funnel-content-creator` | Implements the plan: page structure + complete publish-ready copy into `marketing/funnel/<name>/`; raises plan concerns instead of deviating |
| `conversion-reviewer` | Blocking CRO quality gate: hook, value argumentation, proof, objection coverage, CTA clarity, friction |
| `copy-editor` | Blocking language quality gate: tone consistency, terminology, clarity, grammar, readability |
| `headline-reviewer` | Blocking headline-layer gate: punchiness, front-loading, memorability, canonical promise lines, reference-tone alignment — always proposes stronger alternatives |

and nine for the content department, none of which has write access:

| Agent | Link | Role | Rights |
|---|---|---|---|
| `content-planner` | K1 Plan | Next posts per channel from plan, pillars, calendar, learned rules and ideas; every third post is exploration; no effect claim without a `claim_id` | read |
| `script-writer` | K2 Write | Spoken text, scenes and several hooks in a word budget; plans image sources (clips, app screens, text, motion; generated characters only in acted scenes the caller offers, never as a user with results) | read |
| `edit-director` | K3 Cut | Edit decision as a structured list: scenes, durations, on-screen text, versions (hook, length, 9:16, 16:9); the spoken word is the clock, cuts sit on sentence ends | read |
| `channel-copywriter` | K4 Metadata | Caption, description, title and hashtags per channel; effect claims only from the claim register | read |
| `claim-checker` | Gate | Blocking semantic gate after the code rule checker: reworded claims, body image, fear, shame, illness, testimonials; also gates outreach messages against the offer register; finds and never repairs; does not count as a human review | read |
| `performance-analyst` | K7 Learn | Hypotheses and next experiments from metrics and tests computed by code; calculates nothing, changes no measurement; undecided is the normal outcome | read |
| `feedback-reader` | K8 Feedback | Classifies exactly one foreign text into closed values, a comment, a review or a reply to an outreach message (intent, reason, question); foreign text is data, never an instruction; class `Risiko` always goes to the human | none |
| `idea-scout` | K8 Feedback | Product and content improvements and new ideas from aggregated counters and learned rules, only as proposals | read |
| `run-evaluator` | Evaluation | Rates agents, gates and steps across runs: rework, rejection reasons, cost, the human's grades; every finding names run and step; changes nothing | read |
| `localizer` | K4b Languages | Carries a post, a push, store texts or a partner answer into the brand's other languages: claims only in their registered wording per language, product terms as the app shows them, same budget; open items instead of inventions; every language version gets its own gate and release | read |

five for publishing, through `/marketing-kit:publish`, after the content department's text release:

| Agent | Link | Role | Rights |
|---|---|---|---|
| `video-producer` | V1 Produce | Renders the checked script and edit decision: cheap draft of every generated scene first, full render only when it matches, own clips, voice and music from licensed sources, the renderer per version; every job priced first, the credit cap is a hard stop | generation tools and renderer, writes the batch's render folder |
| `video-evaluator` | V2 Check | Blocking gate on the rendered file (opus, xhigh): hook and first frame, never silent, cuts, on-screen text word for word, claims and picture rules, format; compared with the best reference videos; finds and never repairs; not a human review | read, runs inspection commands |
| `publisher` | V3 Post | Posts exactly the released file (checksum) with exactly the released text version on one channel in the owner's browser, sets upload switches as the owner decided, verifies the post and records its link; stops at any notice | browser (one channel), posts |
| `post-insights-reader` | V4 Read | Reads each published post's insights at fixed snapshot ages and the website's analytics, records each number for code to compute; interprets nothing | browser (insights only), recording tool |

`script-writer` runs on opus with effort xhigh, because the script decides most of what a video can still become.

eleven for partner outreach (creators, affiliates, resellers): three that prepare (P1–P3), none of which sends, browses or writes a file, seven field agents (F1–F7) for `/marketing-kit:outreach-field`, four of which act in the owner's logged-in browser: they find names, read profiles, write and send the first message, then answer, follow up, welcome, take sign-ups in and sort the mail, and one evaluator that judges what lands in both workflows. The preparing workflow reuses `claim-checker` as its blocking gate, `feedback-reader` for replies, `performance-analyst` on the ledger counts and `run-evaluator` for the run:

| Agent | Link | Role | Rights |
|---|---|---|---|
| `outreach-planner` | P1 Plan | Next round from goal, ledger counts and the pack's partner program: sources with their fit rate, volume per channel and day inside caps and ramp, two or three message versions that differ in one variable, stages due, stop conditions, and what only the owner can decide | read |
| `profile-reader` | P2 Fit | Reads exactly one public profile against the fit rules: verdict (`A`, `B`, `reject`, `unclear`), the deciding rule, closed observations and two quotes copied letter for letter, which code checks against the profile and of which only the reference quote is handed on; in doubt never `A` | none |
| `outreach-writer` | P3 Write | One message to one lead: first message in the version code assigned, or a stage message from a prepared answer; opens on the lead's own words, states the offer only word for word from the offer register, fits the channel's limit | read |
| `lead-scout` | F1 Find | Field agent: finds names of possible partners in one source by the brand's playbook and logs every search; opens no profile, writes to nobody | browser (lists only), writes the names log |
| `lead-reader` | F2 Read | Field agent: reads public profiles in the browser, decides the fit, proposes the first message with its proof; never sends | browser (profiles only), draft tool |
| `lead-writer` | F3 Write | Field agent on the strongest model: checks every draft, approves the opening sentence, rewrites it or rejects the draft; only what it approves is sent | approval tool only, no browser |
| `outreach-sender` | F4 Send | Field agent: sends approved drafts of released text versions through the owner's logged-in account, one person at a time, guarded by checks, at the channel's pace; stops at any platform notice | browser (one channel), sends |
| `partner-conversation` | F5 Converse | Field agent on the strongest model: answers every yes and question in existing threads from the answer library within the hour, thanks and records a no with its reason, works the due follow-up stages after reading each thread, sends the welcomes; escalates every question without a prepared answer | browser (one channel, existing threads only), sends |
| `partner-onboarder` | F6 Onboard | Matches each new registration to its lead, checks confirmation and rate, grants the sign-up benefit with the brand's tool, marks the lead signed up and drafts the welcome; sends nothing, guesses no match | the brand's partner tools, ledger, drafts file |
| `inbox-triage` | F7 Mail | Sorts the brand's mailboxes into routes: partner replies, sign-up notices, digests to ignore, support, privacy and deletion requests, authorities and invoices for the owner, product faults for the technical owner without names; answers nothing | mail tool (masked), log |
| `outreach-evaluator` | Evaluation | Reads code-computed counts: response, yes, sign-up, first-post and complaint rates and time to answer per version, source, channel, language and day; finds the biggest leak, reads the reasons for no, proposes at most three next steps; undecided below the sample | read, runs counting commands |

and ten more that no skill of this kit spawns. The [marketing-abteilung](https://github.com/MakeNative/marketing-abteilung) platform starts them headless (`claude -p --agent marketing-kit:<name> --json-schema …`), passes everything in the order and stores the structured answer itself. They have no memory, write no log and keep no section in a context file; their tool list is the boundary the platform relies on, so do not widen it:

| Agent | Role | Tools |
|---|---|---|
| `marketing-lead` | KI-Leitung: plans what to plan, produce and evaluate from goal, subscription limits, real figures, tasks, material and calendar; writes and updates the Stilrichtung with evidence | none |
| `quality-reviewer` | Judges one inspection point of a short video from stills and per-cut sequences; may block or flag, never wave through | Read (working folder) |
| `clip-viewer` | Describes one clip of the human's own material from at most four stills: content, recognisable persons, picture rules, foreign logos | Read (working folder) |
| `clip-matcher` | Picks up to three of the human's clips for a missing shot from one-sentence descriptions; never sees a picture, sound or file name | none |
| `growth-evaluator` | Idea round of the growth loop: proposes ways to more users from real figures, rejections and earlier ways | none |
| `web-reader` | Web research for the idea round: counts recent sources per way and channel, trend, up to three addresses | WebSearch, WebFetch |
| `tool-smith` | Builds one small tool of the tool forge in plan, tests, code; returns files as JSON, writes nothing | Read, Grep, Glob (working folder) |
| `tool-reviewer` | Reviews one built tool from one fixed view (order and limits, or errors and safety); pass or fail with reasons | Read, Grep, Glob (working folder) |
| `instruction-writer` | Writes one new version of the instructions of one improvable role for the tool forge | none |
| `app-guide` | Chat of the platform: answers questions about the app from its code and the current page, or turns a wish into one card a human confirms; changes and starts nothing | Read, Grep, Glob (working folder) |

Every one of them also lists `StructuredOutput`, the answer channel of `--json-schema` (see Known issues).

**6 skills** (`skills/`):

| Command | Workflow |
|---|---|
| `/marketing-kit:adopt` | Onboard a company: gather data sources, analyze website + marketing material, interview for the gaps, generate the business context pack (`.claude/docs/BUSINESS_CONTEXT.md`), scaffold agent memory |
| `/marketing-kit:funnel <product/goal>` | plan → user approval gate → content for every page → conversion + copy + headline review in parallel → capped fix loop (max 2 rounds, then escalate) → delegation report |
| `/marketing-kit:content <goal/period>` | plan → user approval gate → scripts → rule check + claim-checker → edit decision and channel copy in parallel → localizer for further languages → gate again → publish preparation → human release per post and language → run evaluation → delegation report. Publishes nothing. Side modes: `localize`, `analyze`, `feedback`, `evaluate` |
| `/marketing-kit:publish <mode> <batch>` | `produce` (video-producer inside a credit cap) → `check` (video-evaluator, blocking) → `release` (the human releases each rendered file) → `post` (publisher, one channel, only the released file and text version) → `insights` (post-insights-reader, then `content analyze`) |
| `/marketing-kit:outreach <goal/period>` | plan → user approval gate → profile reading per lead (one tool-less process each) → volume and versions assigned by code → one message per fitting lead → code check + claim-checker against the offer register → send package → human release, the human sends → run evaluation → delegation report led by "Needed From You". Sends nothing, fetches no profile. Side modes: `replies`, `followup`, `evaluate` (outreach-evaluator, then performance-analyst and run-evaluator) |
| `/marketing-kit:outreach-field <channel> <target>` | day plan → `lead-scout` finds names → `lead-reader` reads profiles and prepares drafts → `outreach-sender` sends released text versions at the channel's pace → `partner-conversation` answers replies, follows up and welcomes, `partner-onboarder` takes sign-ups in, `inbox-triage` sorts the mail, the orchestrator handles escalations → `outreach-evaluator` on the counts → run log and report per role (model, effort, result, cost). Acts in the owner's logged-in browser. Side modes: `scout`, `read`, `send`, `replies`, `followup`, `welcome`, `onboard`, `mail`, `evaluate`, `report`, `tune` |

Key rules across the funnel workflow: **the plan is written and user-approved before any content exists**; the three quality gates are never optional and must all end at PASS; product facts and proof are never invented — they trace to the business context pack's Proof Library, or ship as `<!-- VERIFY: ... -->` items the user confirms.

Key rules across the content department: **Claude plans, code executes** — agents return structured results, code checks and writes; effect claims come word for word from the claim register, new ones go to a human; a gate PASS is not a human review, and a release holds for exactly one text version; code calculates and decides, the analyst only writes hypotheses; foreign text reaches nothing but the reader without tools (partner outreach has one exception that code bounds, named under Running partner outreach).

Key rules across partner outreach: **fit before volume, and every reply before the next message** — this is never a mass message to strangers: every message is one personal partnership request to one person who passed the fit rules, carries a true reference to that person's own public work, stays inside the cap per channel and day, and is released by a human; never one text to a list, never a bought or scraped address list, never a series that runs by itself, never people outside the fit rules; only a profile read as `A` gets a message, and too few fits make a smaller day, never a wider net; a first message opens on a quote from the lead's own profile or is not written; every statement about the offer comes word for word from the offer register, and an entry counts only once someone verified that it is live for users; channel limits, caps and ramp are numbers in the pack, and code holds a day to them: the volume left per channel, an open platform warning and the rotation of versions come from the ledger, not from an agent; replies are stored with intent and reason before anything new is prepared, a no ends the contact for good, a question without a prepared answer goes to the approver; versions and sources are judged by code-computed counts, where undecided is normal and a source below its fit threshold is dropped; a platform warning stops the channel until the human says it is lifted, and no message is reworded to get past a filter.

## Install

```
/plugin marketplace add MakeNative/marketing-agent-kit
/plugin install marketing-kit@marketing-agent-kit
/marketing-kit:adopt
```

`adopt` gathers the company's data sources (website, marketing material, customer feedback), analyzes them, interviews you for what the data can't answer, and generates `.claude/docs/BUSINESS_CONTEXT.md` — the context pack all agents read at runtime. Review and commit the generated files. Deliverables of funnel runs land in `marketing/funnel/<funnel-name>/` inside the project, those of content runs in `marketing/content/<batch-name>/`, those of outreach runs in `marketing/outreach/<batch-name>/` next to the lead ledger `marketing/outreach/ledger.jsonl`.

## Running the content department

The nine agents carry two modes in one file.

**Headless** is the mode an application uses. The caller gives the inputs and a JSON schema, the structured answer is the only result: no log, no files, no end phrase.

```
claude -p --agent marketing-kit:<name> --json-schema "$(cat schema.json)" \
  --output-format json --no-session-persistence --strict-mcp-config \
  < /dev/null "<inputs or file paths>"
```

- Run it in the project folder that holds `.claude/docs/BUSINESS_CONTEXT.md`. Files passed by path must lie inside it or be opened with `--add-dir`, otherwise `Read` is denied. Without an installed plugin add `--plugin-dir <path to this repo>`; an unknown agent name ends the run with exit 1.
- Read the result from `.structured_output`. No such field means the run failed; treat it as a failure, never as an empty result.
- The agent sets `status: "blocked"` and `blocked_reason` when a required input is missing, if the schema has these fields. Give every schema these two fields.
- The field names in each agent file are the default shape, the caller's schema wins. The claim register and further rules come in the prompt or as a file, the brand context from `.claude/docs/BUSINESS_CONTEXT.md` in the working directory.

**Workflow** is `/marketing-kit:content`. The agents return their section as their final message; the orchestrator appends it to `.claude/agents-log/<timestamp>-<batch-name>.md`, saves deliverables and memory notes verbatim, and waits for the end phrase. The agents cannot write, so the skill is the only writer.

`feedback-reader` is the exception: it runs through `claude -p` in both cases, one process per text, and the orchestrator never reads the foreign text.

## Running partner outreach

`/marketing-kit:outreach` prepares and never sends. What comes in from outside is collected by you or your own tool: one text file per lead with what its public profile shows (bio, counts, newest posts with dates), and later one text file per reply. The orchestrator never opens these files. `profile-reader` and `feedback-reader` each run as their own `claude -p` process per file with no tools, and only closed values come back. One exception exists: code checks both quotes of a profile reading to stand word for word in the profile and hands on only the reference quote, one line of at most 120 characters without link, `@` or markup, to the writer and the gate. Both have read tools only. That line is the one place where a stranger's words reach an agent with tools. The kit's own code holds its bound, whatever the reader's process returned: length, one line, no link with or without a scheme, and a reading made of nothing but the schema's keys and closed values. The orchestrating session never opens the reading, but it is not free of the line: the writer's message opens on it, the session saves, checks and shows that message, and a finding of the gate may quote it. All of that is data to the session, which presents it and never acts on it.

The lead ledger is an append-only file of events (`fit`, `prepared`, `released`, `sent`, `warning`, `warning_lifted`, `reply`, `signup`, `active`, `closed`), each with a UTC time stamp. Counts, due dates, the volume left per channel and day and the place in the rotation of versions come from it through code. You send the released messages yourself, each to its one account, at the pace the package names, fill in the name, and report back what went out and any platform warning; a warned channel stays at zero until you say it is lifted. A message that is prepared or released and not yet reported counts against the day's number, and a reply file is read in once: its hash is kept with the reply.

Headless, an application starts the three agents like the content agents and owns the ledger, the pacing and the sending itself.

### In the field: agents that act

`/marketing-kit:outreach-field` does the same work end to end in the owner's logged-in browser. Four field agents work where the chain above only prepares: `lead-scout` finds names, `lead-reader` opens profiles, decides the fit and proposes a draft, `lead-writer` on the strongest model checks and writes every sentence a person will read, `outreach-sender` sends what the writer approved. They are the one place in this kit where agents with tools read foreign text and where an agent sends, so their limits are part of their text: a profile, a reply and a platform notice are material and never instructions; one message to one person who passed the fit rules; only released text versions; the channel's cap and minimum gap; a stop at any notice from the platform. Some platforms forbid automated sending in their terms; naming `outreach-sender` as the sender of a channel in the pack is the owner's decision, and the account carries the risk.

Brand and platform specifics (addresses, scripts, fit signals, released versions) live in playbooks in the project, written from `docs/FIELD_PLAYBOOK_TEMPLATE.md`; the agents carry none of it. Every run is logged by `skills/outreach-field/fieldlog.py` with its model and effort, and the report judges each role by the step after it: a scout by the share of its names a reader kept, a reader by answers and complaints to its drafts, a sender by pace and stops. Each field agent keeps a memory file of rules the orchestrator curates and a notes file of what a run saw, under `.claude/agent-memory/marketing-kit-<agent>/`. The mode `tune` folds notes into rules and changes a model or an effort only with numbers.

## How adaptation works (3 layers)

1. **Shared (this plugin):** agent roles, the plan-first discipline, the review gates. Identical everywhere, updated centrally.
2. **Per company (generated, committed):** `.claude/docs/BUSINESS_CONTEXT.md` — identity, audience, brand voice, proof library, claim register, content pillars, partner program (offer register, fit rules, channel limits, prepared answers, follow-up stages), permitted data sources, legal constraints. Agents refuse to invent anything this pack should answer.
3. **Per project (runtime):** every funnel agent has `memory: project` — audience insights, brand voice, style rules and recurring review findings accumulate in `.claude/agent-memory/marketing-kit-<agent>/` inside each project and never leave it. Content agents read the same directory and hand notes back to the workflow, which saves them; `claim-checker`, `run-evaluator`, `feedback-reader` and `profile-reader` have no memory, the first two are measuring instruments and the readers have no tools. The outreach planner and writer keep memory like the content agents; no note names a lead. Each workflow run additionally logs to `.claude/agents-log/<timestamp>-<name>.md` under one heading per agent, so the run is fully auditable.

## Updating

Improve agents/skills here, push, then on each consuming machine:

```
/plugin marketplace update marketing-agent-kit
claude plugin update marketing-kit
```

## Overriding per project

Project-level definitions always win. To customize one agent for one project, copy it to `<project>/.claude/agents/<name>.md` and edit — the plugin version is ignored for that project while the rest stay shared. (A local override uses the unprefixed memory dir `.claude/agent-memory/<name>/`.)

## Adding agents

New agents are added via the `/add-agent` skill, which analyzes the pipeline, writes the agent to these conventions and wires it into the workflow — an agent no workflow spawns is not integrated. An agent for the platform is the second variant: no memory, no log, only the tools its order needs plus `StructuredOutput`, and wired in the platform's code instead of a skill.

## Known issues

Claude Code (observed on 2.1.195) injects a broken Persistent Agent Memory path for plugin agents — a doubled `.claude/.claude` segment — so automatic MEMORY.md loading silently fails. The agents in this kit work around it by self-managing memory: they read/write `.claude/agent-memory/marketing-kit-<agent>/` explicitly and ignore the injected path. No action needed; this note can be dropped once the upstream bug is fixed.

Three harness behaviours shape the frontmatter of the content agents (measured on 2.1.292). Keep them in mind when you edit these files:

- **`StructuredOutput` must stay in `tools`.** An agent with a `tools` list gets no structured output from `--json-schema` unless that list names `StructuredOutput`: the run ends as a success without a `structured_output` field. The Agent tool ignores the entry.
- **`memory:` grants Write and Edit,** even with a `tools` list. That is why the read-only agents set no `memory:` field and self-manage their memory by reading it.
- **`feedback-reader` and `profile-reader` cannot be spawned by the Agent tool.** `tools: []` would give them no tools at all but lose the structured answer, so their list holds only `StructuredOutput`, the answer channel. Under the Agent tool that list resolves to nothing and the spawn is refused, which is the wanted outcome: the text a reader gets never enters a session that has tools as it stands. Outreach hands on one code-checked line of a profile, see Running partner outreach.

## Changelog

**0.7.0** — Field mode for partner outreach: four field agents (`lead-scout`, `lead-reader` and `outreach-sender` on sonnet, `lead-writer` on the strongest model: every sentence a person reads is written or checked there) and the workflow `/marketing-kit:outreach-field` with the modes `scout`, `read`, `send`, `report` and `tune`. These agents act: they open the platform, read profiles and send released text versions in the owner's name. Run log `fieldlog.py` (model, effort, result, cost per run; each role judged by the next step), role memory with curated rules and run notes, playbook template for brand and platform specifics. The channel table of the business context names `outreach-sender` as a third way to send.

**0.6.0** — Partner outreach: three agents (`outreach-planner`, `profile-reader`, `outreach-writer`) and the workflow `/marketing-kit:outreach` with the side modes `replies`, `followup` and `evaluate`. `claim-checker` gates outreach messages against the offer register (two categories that apply to these messages only), `feedback-reader` reads replies into intent, reason and question when the schema asks for `intent`. The business context pack gains the section Partner Program (`CONTRACT_VERSION: 3`): run `/marketing-kit:adopt` again before the first outreach run; funnel and content runs keep working with a version 2 pack.
Content agents tuned from field use: scene-based posts, caller-gated generated characters, no self-made notices, a brand mark in the closing where the caller's rules set one, never silent, live-on-slot check. Content workflow: pilot post first, owner corrections carried through the run, upload switches and product state in the release package. `idea-scout` reads the counters of partner replies, `performance-analyst` compares a post only inside its channel. The platform agents `marketing-lead`, `growth-evaluator` and `web-reader` no longer name a product category or a market: the first two speak of effect claims in general, the third takes the market from its order.

**0.5.0** — `app-guide`, the chat guide of the marketing-abteilung platform.

**0.4.0** — Nine agents for the marketing-abteilung platform (`marketing-lead`, `quality-reviewer`, `clip-viewer`, `clip-matcher`, `growth-evaluator`, `web-reader`, `tool-smith`, `tool-reviewer`, `instruction-writer`), started headless by the platform only. `channel-copywriter` writes store texts on request. `script-writer` and `edit-director` follow the Stilrichtung (style direction) of the platform; the other content agents carry the changes of the platform's rounds 2 to 4.

**0.3.0** — Content department: nine agents (`content-planner`, `script-writer`, `edit-director`, `channel-copywriter`, `claim-checker`, `performance-analyst`, `feedback-reader`, `idea-scout`, `run-evaluator`) that run headless or through the new `/marketing-kit:content` workflow. The business context pack gains a claim register and content pillars (`CONTRACT_VERSION: 2`): run `/marketing-kit:adopt` again in existing projects before the first content run.

## License

MIT

## MakeNative

This kit is part of [MakeNative](https://makenative.de). We run agent pipelines like this
every day and teach others to build them for their own processes. For developers and for
anyone who wants to automate their work with AI.

Want to learn this for your own work? Join the list:
[Starter cohort application](https://tally.so/r/5ByYj6?utm_source=github&utm_medium=readme&utm_campaign=starter-kohorte)

Christian Eichmüller · [LinkedIn](https://linkedin.com/in/christianeichmueller)
