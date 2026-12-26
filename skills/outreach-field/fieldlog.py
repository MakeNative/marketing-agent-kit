#!/usr/bin/env python3
"""Run log of the field agents of /marketing-kit:outreach-field: who ran on which model and effort, what each run
handled, and what came of it one step later. Python 3.9+, standard library only.

    fieldlog.py start   --run R --role scout|reader|writer|sender|conversation|onboarder|triage|evaluator --model M --effort E [--note TEXT]
    fieldlog.py event   --run R --result RESULT [--item ID] [--detail TEXT]
    fieldlog.py outcome --item ID --result answered_yes|answered_no|signed_up|complaint [--detail TEXT]
    fieldlog.py finish  --run R [--tokens N] [--tool-uses N] [--duration-s N] [--note TEXT]
    fieldlog.py report  [--since YYYY-MM-DD]

The orchestrator starts and finishes runs; an agent writes events only for a run that exists.
Results per role:
    scout:  search (one per search, detail "keyword|market|seen|kept") and found (one per new name, item = lead id)
    reader: A | drop | unclear | skipped
    writer: approved | rewritten | rejected   (the model that writes or checks every sentence a person will read)
    sender: sent | skipped | guard | error
    conversation: answered | followed_up | skipped | escalated | guard | error   (replies and follow-ups in existing threads)
    onboarder: onboarded | escalated | skipped | error
    triage: routed | ignored | escalated
    evaluator: no events; it reads the report and the ledger
The orchestrator writes an outcome when a person answers or signs up, or complains about the message.

The report judges each role by the step after it: a scout by the share of its names a reader kept, a reader by
the answers to its drafts, a sender by pace and stops. Tokens per unit show what a kept name, a draft and a sent
message cost on each model and effort.

The database is marketing/outreach/field/field.db under the current directory (override with FIELDLOG_DB).
"""
import argparse
import os
import sqlite3
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
  run_id TEXT PRIMARY KEY, role TEXT NOT NULL, model TEXT, effort TEXT, started_at TEXT, ended_at TEXT,
  tokens INTEGER, tool_uses INTEGER, duration_s INTEGER, note TEXT
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY, run_id TEXT NOT NULL, item TEXT, at TEXT NOT NULL, result TEXT NOT NULL, detail TEXT
);
CREATE TABLE IF NOT EXISTS outcomes (
  id INTEGER PRIMARY KEY, item TEXT NOT NULL, at TEXT NOT NULL, result TEXT NOT NULL, detail TEXT
);
CREATE INDEX IF NOT EXISTS events_item ON events(item);
CREATE INDEX IF NOT EXISTS events_run ON events(run_id);
CREATE INDEX IF NOT EXISTS outcomes_item ON outcomes(item);
"""
EVENTS = ("search", "found", "A", "drop", "unclear", "skipped", "approved", "rewritten", "rejected", "sent", "guard", "error",
          "answered", "followed_up", "escalated", "onboarded", "routed", "ignored")
OUTCOMES = ("answered_yes", "answered_no", "signed_up", "complaint")


def connect():
    path = Path(os.environ.get("FIELDLOG_DB", "marketing/outreach/field/field.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=30)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def cmd_start(con, args):
    con.execute("INSERT OR REPLACE INTO runs (run_id, role, model, effort, started_at, note) VALUES (?,?,?,?,?,?)",
                (args.run, args.role, args.model, args.effort, args.at or now(), args.note))
    con.commit()
    print(f"run {args.run} started ({args.role}, {args.model}, effort {args.effort})")


def cmd_event(con, args):
    if not con.execute("SELECT 1 FROM runs WHERE run_id=?", (args.run,)).fetchone():
        raise SystemExit(f"unknown run {args.run}: the orchestrator starts runs")
    con.execute("INSERT INTO events (run_id, item, at, result, detail) VALUES (?,?,?,?,?)",
                (args.run, args.item, args.at or now(), args.result, args.detail))
    con.commit()


def cmd_outcome(con, args):
    con.execute("INSERT INTO outcomes (item, at, result, detail) VALUES (?,?,?,?)", (args.item, args.at or now(), args.result, args.detail))
    con.commit()


def cmd_finish(con, args):
    con.execute("UPDATE runs SET ended_at=?, tokens=coalesce(?, tokens), tool_uses=coalesce(?, tool_uses), "
                "duration_s=coalesce(?, duration_s), note=coalesce(?, note) WHERE run_id=?",
                (args.at or now(), args.tokens, args.tool_uses, args.duration_s, args.note, args.run))
    con.commit()
    print(f"run {args.run} finished")


def hours(run):
    if run["duration_s"]:
        return run["duration_s"] / 3600
    if not run["started_at"]:
        return 0
    end = datetime.strptime(run["ended_at"] or now(), "%Y-%m-%d %H:%M:%S")
    return max((end - datetime.strptime(run["started_at"], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600, 0.01)


def share(part, whole):
    return f"{100 * part / whole:.0f} %" if whole else "-"


def per(tokens, units):
    return f"{tokens / units / 1000:.0f}k" if tokens and units else "-"


def outcomes_of(con, run_id, result):
    row = con.execute(
        "SELECT count(DISTINCT e.item) items, "
        "count(DISTINCT CASE WHEN o.result IN ('answered_yes','answered_no','signed_up','complaint') THEN e.item END) answered, "
        "count(DISTINCT CASE WHEN o.result IN ('answered_yes','signed_up') THEN e.item END) yes, "
        "count(DISTINCT CASE WHEN o.result='complaint' THEN e.item END) complaints "
        "FROM events e LEFT JOIN outcomes o ON o.item=e.item WHERE e.run_id=? AND e.result=?", (run_id, result)).fetchone()
    return row


def cmd_report(con, args):
    runs = con.execute("SELECT * FROM runs WHERE coalesce(started_at,'') >= ? ORDER BY role, started_at", (args.since,)).fetchall()
    print("run | role | model | effort | hours | result | per hour | next step | tokens per unit")
    print("---|---|---|---|---|---|---|---|---")
    for run in runs:
        count = {row["result"]: row["n"] for row in con.execute(
            "SELECT result, count(*) n FROM events WHERE run_id=? GROUP BY result", (run["run_id"],))}
        h = hours(run)
        name = run["run_id"] + ("" if run["ended_at"] else " (running)")
        if run["role"] == "scout":
            found = count.get("found", 0)
            judged = con.execute(
                "SELECT count(DISTINCT r.item) n, count(DISTINCT CASE WHEN r.result='A' THEN r.item END) a FROM events f "
                "JOIN events r ON r.item=f.item AND r.result IN ('A','drop','unclear') WHERE f.run_id=? AND f.result='found'",
                (run["run_id"],)).fetchone()
            result = f"{count.get('search', 0)} searches, {found} new names"
            pace, units = (f"{found / h:.0f} names" if h else "-"), found
            after = f"read {judged['n']}, fitting {share(judged['a'], judged['n'])}"
        elif run["role"] == "reader":
            a, read = count.get("A", 0), count.get("A", 0) + count.get("drop", 0) + count.get("unclear", 0)
            sent = con.execute(
                "SELECT count(DISTINCT a.item) n FROM events a JOIN events s ON s.item=a.item AND s.result='sent' "
                "WHERE a.run_id=? AND a.result='A'", (run["run_id"],)).fetchone()["n"]
            got = outcomes_of(con, run["run_id"], "A")
            result = f"{read} read: {a} A, {count.get('drop', 0)} drop, {count.get('unclear', 0)} unclear ({share(a, read)} fitting)"
            pace, units = (f"{read / h:.0f} profiles" if h else "-"), a
            after = f"sent {sent}, answers {got['answered']}, yes {got['yes']}, complaints {got['complaints']}"
        elif run["role"] == "writer":
            ok, new, no = count.get("approved", 0), count.get("rewritten", 0), count.get("rejected", 0)
            got = outcomes_of(con, run["run_id"], "approved")
            got2 = outcomes_of(con, run["run_id"], "rewritten")
            result = f"{ok + new + no} checked: {ok} approved, {new} rewritten, {no} rejected"
            pace, units = (f"{(ok + new + no) / h:.0f} drafts" if h else "-"), ok + new
            after = (f"answers {got['answered'] + got2['answered']}, yes {got['yes'] + got2['yes']}, "
                     f"complaints {got['complaints'] + got2['complaints']}")
        elif run["role"] == "conversation":
            ans, fol = count.get("answered", 0), count.get("followed_up", 0)
            got = outcomes_of(con, run["run_id"], "answered")
            got2 = outcomes_of(con, run["run_id"], "followed_up")
            result = (f"{ans} answered, {fol} followed up, {count.get('skipped', 0)} skipped, "
                      f"{count.get('escalated', 0)} to the owner, {count.get('guard', 0)} check stops")
            pace, units = (f"{(ans + fol) / h:.0f} messages" if h else "-"), ans + fol
            after = (f"sign-ups {got['yes'] + got2['yes']} (yes or signed up after it), "
                     f"complaints {got['complaints'] + got2['complaints']}")
        elif run["role"] in ("onboarder", "triage"):
            done = count.get("onboarded", 0) + count.get("routed", 0)
            result = (f"{done} handled, {count.get('ignored', 0)} ignored, {count.get('escalated', 0)} to the owner, "
                      f"{count.get('error', 0)} errors")
            pace, units = (f"{done / h:.0f} items" if h else "-"), done
            after = "-"
        elif run["role"] == "evaluator":
            result, pace, units, after = "report", "-", 0, "-"
        else:
            sent_n = count.get("sent", 0)
            got = outcomes_of(con, run["run_id"], "sent")
            result = (f"{sent_n} sent, {count.get('skipped', 0)} skipped, {count.get('guard', 0)} check stops, "
                      f"{count.get('error', 0)} errors")
            pace, units = (f"{sent_n / h:.0f} messages" if h else "-"), sent_n
            after = f"answers {got['answered']}, yes {got['yes']}, complaints {got['complaints']}"
        print(f"{name} | {run['role']} | {run['model'] or '?'} | {run['effort'] or '?'} | {h:.1f} | {result} | {pace} | {after} | "
              f"{per(run['tokens'], units)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start")
    p.add_argument("--run", required=True)
    p.add_argument("--role", required=True, choices=("scout", "reader", "writer", "sender", "conversation", "onboarder", "triage", "evaluator"))
    p.add_argument("--model", required=True)
    p.add_argument("--effort", required=True)
    p.add_argument("--note")
    p.add_argument("--at")
    p = sub.add_parser("event")
    p.add_argument("--run", required=True)
    p.add_argument("--result", required=True, choices=EVENTS)
    p.add_argument("--item")
    p.add_argument("--detail")
    p.add_argument("--at")
    p = sub.add_parser("outcome")
    p.add_argument("--item", required=True)
    p.add_argument("--result", required=True, choices=OUTCOMES)
    p.add_argument("--detail")
    p.add_argument("--at")
    p = sub.add_parser("finish")
    p.add_argument("--run", required=True)
    p.add_argument("--tokens", type=int)
    p.add_argument("--tool-uses", type=int)
    p.add_argument("--duration-s", type=int)
    p.add_argument("--note")
    p.add_argument("--at")
    p = sub.add_parser("report")
    p.add_argument("--since", default="2000-01-01")
    args = parser.parse_args()
    con = connect()
    {"start": cmd_start, "event": cmd_event, "outcome": cmd_outcome, "finish": cmd_finish, "report": cmd_report}[args.command](con, args)


if __name__ == "__main__":
    main()
