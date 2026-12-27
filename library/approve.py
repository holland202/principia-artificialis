#!/usr/bin/env python3
"""approve.py: one sentence from its owner turns a rule on for the Veritas Library (note088 D5).

  python library/approve.py propose       say in plain words what would be allowed, and print the sentence that allows it
  python library/approve.py record URL    read the owner's comment at URL; if it holds the sentence, put the rule in force
  python library/approve.py check         read the comment behind every policy in the log again, and judge it again
  python library/approve.py history       compare the policy log with all its earlier versions in git: it may only have grown

exit 0: done | 1: refused, with the reason (check: a policy has no approval behind it, the comment was changed or is gone, or the
examiner, the field table or the contract in use is not the approved one; history: an earlier line was changed or cut off)
| 2: GitHub or git could not tell

A proposal is a file that names the rule, the code of the librarian and the examiner, the field table, the drift fields, who may
settle a review, and the contract with its boundary. Its own SHA-256 is its name. If anything it names changes, its name no
longer fits, and the sentence is worth nothing.

Only the owner's own words count: a comment by his account that GitHub says no app posted and nobody edited, and that holds the
sentence and nothing else, so that a longer text he is asked to paste cannot carry it unseen. GitHub cannot tell a person from a
script that holds his token. The comment as read is stored beside the policy, so anyone can compare it.
Standard library only. GITHUB_TOKEN is used if it is set.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import librarian as L  # noqa: E402

REPO, ACCOUNT, OWNER = "holland202/principia-artificialis", "holland202", "Chad Holland"
RULE = "strict-1.15"  # note082 Amendment 9 and note089 D2; the librarian that applies it is named by its hash
TABLE = os.path.join("schema", "note082_fields_4.json")
SENTENCE = "I approve library policy "
COMMENT = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/(?:issues|pull)/\d+#issuecomment-(\d+)")


class Refused(Exception):
    pass


class Unreadable(Exception):
    """GitHub gave no usable answer. That is never the same as "refused"."""


def read(*parts):
    with open(os.path.join(HERE, *parts), "rb") as f:
        return f.read()


def save(raw, *parts):
    path = os.path.join(HERE, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    L.put(path, raw)


def canon(o):
    return L.canonical(o).encode("utf-8")


def proposal(at):
    """What the files as they stand now would mean if they were approved. The boundary moves once, when the first rule is put
    in force, to the end of the ledger. After that it stays, so that no decision with a reason can ever lose it."""
    contract, ledger, code = L.strict_json(read("examiner_contract.json")), read("ledger.jsonl"), L.sha256_hex(read("librarian.py"))
    log = os.path.join(HERE, contract["policy_log"])
    if not os.path.exists(log) or not os.path.getsize(log):
        if any("policy" in json.loads(x) for x in ledger.splitlines()):
            raise Refused("the policy log is empty, but the ledger holds decisions that name a policy")
        contract["boundary"] = {"lines": ledger.count(b"\n"), "sha256": L.sha256_hex(ledger)}
    contract["code_allowlist"] = sorted(set(contract["code_allowlist"]) | {code})
    return {"schema": "note088-proposal/1", "proposed_at": at, "rule": RULE, "librarian_sha256": code,
            "examiner_sha256": L.sha256_hex(read("examiner.py")), "table_sha256": L.sha256_hex(read(TABLE)),
            "mutable": L.load_mutable(), "resolvers": [OWNER], "approver": OWNER, "contract": contract,
            "ledger": {"lines": ledger.count(b"\n"), "sha256": L.sha256_hex(ledger)}}


def in_words(p):
    """The proposal for a person. Numbers come from the proposal and the ledger it names."""
    lines = [json.loads(x) for x in read("ledger.jsonl").splitlines()[:p["contract"]["boundary"]["lines"]]]
    bare = sum(e["event"] != "QUARANTINE" for e in lines)
    drift = "; ".join("%s: %s" % (k, ", ".join("%s (at least %s)" % (f["unit"], f["min"]) for f in v)) for k, v in sorted(p["mutable"].items()))
    return "\n".join([
        "What you would allow:",
        "- From the next run on, the librarian decides by its rule %s, and each decision names that rule, its evidence and your approval." % p["rule"],
        "- Numbers that may move without a person looking: %s." % (drift or "none"),
        "- Only %s settles a review. The code asks for that name and a link; whether the link shows a comment of his, nobody checks." % " or ".join(p["resolvers"]),
        "- A paper whose authors gave it a new title is marked RENAMED, and no longer FAILED, if one of its older versions on arXiv has exactly the library's title.",
        "- If arXiv gives no clear answer, nothing is said against a paper. At the door, a paper with an outdated title is still turned away.",
        "- The %d decisions in the first %d ledger lines name no reason. They stay as they are, marked UNPINNED for good." % (bare, len(lines)),
        "- The examiner that checks all this, and what it accepts as evidence (field table 4).",
        "It allows nothing else. If the librarian, the examiner, the table or the ledger changes first, the sentence no longer fits.",
        "You can take it back at any time: edit or delete your comment. The weekly run looks at it before it decides, and again before it publishes. "
        "If you take it back between the two, that run still decides, but nothing of it is published."])


def approved_name(body):
    """The name in the approval sentence, if the comment is that sentence and nothing else (K1.4)."""
    m = re.fullmatch(SENTENCE + "([0-9a-f]{64})", body.strip())
    if not m:
        raise Refused("the comment must be the sentence and nothing else")
    return m.group(1)


def github(path):
    """GitHub's JSON answer. None: it says there is no such thing."""
    head = {"Accept": "application/vnd.github+json", "User-Agent": "veritas-library-approve"}
    if os.environ.get("GITHUB_TOKEN"):
        head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=head), timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return None
        raise


def comment(url, get):
    """What GitHub says about the comment, reduced to the fields the approval rests on. The link is GitHub's own (K6.1): the
    page number in a link can be anything, and one comment under two links would make two policies out of one sentence."""
    m = COMMENT.fullmatch(url)
    if not m or m.group(1) != REPO:
        raise Refused("not a link to a comment on an issue or pull request of %s" % REPO)
    try:
        c = get("/repos/%s/issues/comments/%s" % (REPO, m.group(2)))
    except (OSError, ValueError) as e:
        raise Unreadable("%s: %s" % (type(e).__name__, e))
    if c is None:
        raise Refused("the comment is gone")
    own = COMMENT.fullmatch(c.get("html_url") or "")
    if not own or own.groups() != m.groups():
        raise Refused("GitHub gives another link for this comment, or none")
    app = c.get("performed_via_github_app", {"slug": "not stated"})
    return {"url": own.group(0), "account": (c.get("user") or {}).get("login"), "app": None if app is None else app.get("slug") or "without a name",
            "created_at": c.get("created_at"), "updated_at": c.get("updated_at"), "body": c.get("body") or ""}


def by_owner(c):
    """Refuses unless the comment is the owner's, posted by hand and never edited."""
    if c["account"] != ACCOUNT:
        raise Refused("posted by %s, not by %s" % (c["account"], ACCOUNT))
    if c["app"] is not None:
        raise Refused("posted through an app: %s" % c["app"])
    if not L.is_time(c["created_at"]) or c["updated_at"] != c["created_at"]:
        raise Refused("the comment was edited, or GitHub gives no time for it")


def policy_of(p, c):
    """The policy snapshot that the proposal p and the owner's comment c make together, as bytes. Nothing else goes into it."""
    return canon({"schema": "note082-policy/1", "rule": p["rule"], "librarian_sha256": p["librarian_sha256"], "mutable": p["mutable"],
                  "resolvers": p["resolvers"], "approved_by": p["approver"], "approval_ref": c["url"], "approved_at": c["created_at"]})


def last_approval(contract):
    """When the comment behind the last line of the log was posted. "": the log is empty."""
    log = os.path.join(HERE, contract["policy_log"])
    lines = read(log).splitlines() if os.path.exists(log) else []
    if not lines:
        return ""
    try:
        return L.strict_json(read("approvals", L.strict_json(lines[-1])["id"] + ".json"))["created_at"] + ""
    except (OSError, ValueError, KeyError, TypeError):
        raise Refused("no comment is recorded for the last line of the policy log")


def record(url, now, get):
    """Puts the rule in force, or refuses and writes nothing. The log line comes last: until then no rule is in force."""
    c = comment(url, get)
    by_owner(c)
    name = approved_name(c["body"])
    path = os.path.join("proposals", name + ".json")
    if L.stored(os.path.join(HERE, "proposals"), name, ".json") is None:
        raise Refused("there is no proposal of that name here")
    p = L.strict_json(read(path))
    if c["created_at"] < p["proposed_at"]:
        raise Refused("the comment is older than the proposal")
    today = proposal(p["proposed_at"])
    if L.sha256_hex(canon(today)) != name:
        raise Refused("changed since the proposal: %s" % ", ".join(sorted(k for k in p if today.get(k) != p[k])))
    if c["created_at"] <= last_approval(p["contract"]):
        raise Refused("the comment is not newer than the last approval in the log")
    at = max(now, c["created_at"])
    policy = policy_of(p, c)
    pid, contract = L.sha256_hex(policy), p["contract"]
    save(read("librarian.py"), contract["code_dir"], p["librarian_sha256"] + ".py")
    save(policy, contract["policy_dir"], pid + ".json")
    save(canon(dict(c, proposal=name)), "approvals", pid + ".json")
    save((json.dumps(contract, indent=1, sort_keys=True) + "\n").encode("utf-8"), "examiner_contract.json")
    L.put(os.path.join(HERE, contract["policy_log"]), canon({"event": "POLICY", "id": pid, "at": at, "effective_from": at}) + b"\n", "ab")
    return pid


def exchanged():
    """Which of the examiner, the field table and the contract in use is not the one that the latest approval names (K1.5).
    That the saved name is the one in the owner's comment is approval_state's part; check() asks both (LIBRARY-GAPS-001)."""
    contract = L.strict_json(read("examiner_contract.json"))
    log = os.path.join(HERE, contract["policy_log"])
    if not os.path.exists(log) or not os.path.getsize(log):
        return []
    try:
        latest = L.strict_json(read(contract["policy_log"]).splitlines()[-1])["id"]
        p = L.strict_json(L.stored(os.path.join(HERE, "proposals"), L.strict_json(read("approvals", latest + ".json"))["proposal"], ".json") or b"")
    except (OSError, ValueError, KeyError, TypeError):
        return ["the approval itself: it is not recorded here"]
    now = {"examiner_sha256": L.sha256_hex(read("examiner.py")), "table_sha256": L.sha256_hex(read(TABLE)), "contract": contract}
    return sorted(k for k in now if now[k] != p[k])


def approval_state(pid, get):
    """(state, when the comment was posted). VERIFIED only if the owner's comment, read and judged again now, together with its
    proposal makes exactly this policy (K5)."""
    try:
        kept = L.strict_json(read("approvals", pid + ".json"))
        link = kept["url"]
    except (OSError, ValueError, KeyError, TypeError):
        return "NOT AN APPROVAL: no comment is recorded for it", None
    try:
        c = comment(link, get)
    except Unreadable:
        return "UNREACHABLE", None
    except Refused:
        return "GONE", None
    if any(kept.get(k) != c[k] for k in c):
        return "CHANGED", None
    try:
        by_owner(c)
        p = L.stored(os.path.join(HERE, "proposals"), approved_name(c["body"]), ".json")
        if kept.get("proposal") != approved_name(c["body"]):  # exchanged() trusts the saved name, so it has to be the owner's (LIBRARY-GAPS-001)
            raise Refused("the proposal saved with it is not the one the owner named")
        made = p and L.sha256_hex(policy_of(L.strict_json(p), c))
    except (Refused, ValueError, KeyError) as e:
        return "NOT AN APPROVAL: %s" % e, None
    return ("VERIFIED", c["created_at"]) if made == pid else ("NOT AN APPROVAL: the owner approved something else", None)


def check(get, now):
    """[(policy, state)] for every line of the log, in order. One sentence puts a rule in force once and in its own place (K6): a
    line takes effect when it was written, after its comment and not before the line above; and each comment is newer than the
    one above. Without this an old approval could come back by a second line, or by a later date on its own line. The librarian's
    own reader is asked about each line (K6.4): one that it skips leaves an older rule in force, however proper it looks here."""
    contract = L.strict_json(read("examiner_contract.json"))
    log, folder = (os.path.join(HERE, contract[k]) for k in ("policy_log", "policy_dir"))
    raw = read(log) if os.path.exists(log) else b""
    states, written, said = [], "", ""
    for line in raw.removesuffix(b"\n").split(b"\n") if raw else []:
        try:
            row = L.strict_json(line)
            pid, at, effective = str(row["id"]), row["at"], row["effective_from"]
            dated = L.is_time(at) and effective == at
        except (ValueError, KeyError, TypeError):
            states.append(("a line that names no policy", "NOT AN APPROVAL"))
            continue
        state, posted = approval_state(pid, get)
        seen = L._activation(line, folder, contract["approvers"])
        if state == "VERIFIED" and posted <= said:
            state = "NOT AN APPROVAL: its comment is not newer than the one above it in the log"
        elif state in ("VERIFIED", "UNREACHABLE") and not (dated and max(written, posted or "") <= at <= now):
            state = "NOT AN APPROVAL: the dates on its line are not the ones it was put in force with"
        elif state in ("VERIFIED", "UNREACHABLE") and (seen is None or seen[1] != pid or seen[2] is None):
            state = "NOT AN APPROVAL: the librarian does not read this line as this policy"
        states.append((pid, state))
        written, said = max(written, at) if dated else written, max(said, posted or "")
    return states


def git(*args):
    try:
        p = subprocess.run(["git"] + list(args), cwd=HERE, capture_output=True)
    except OSError as e:
        raise Unreadable("git: %s" % e)
    if p.returncode:
        raise Unreadable("git %s: %s" % (args[0], p.stderr.decode("utf-8", "replace").strip()[:150]))
    return p.stdout


def history():
    """(versions of the policy log that this branch has had, the commits whose version is not an exact beginning of the log as it
    stands now). Of a merge only the first parent counts, the branch's own past (K7). A log only grows; a line cut off its end
    leaves every other check content and an older rule in force."""
    name = L.strict_json(read("examiner_contract.json"))["policy_log"]
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise Unreadable("git: this clone does not hold the whole history")
    log = read(name) if os.path.exists(os.path.join(HERE, name)) else b""
    commits = git("log", "--first-parent", "--format=%H", "--", name).decode("ascii").split()
    lost = [c for c in commits if git("ls-tree", "--name-only", c, "--", name) and not log.startswith(git("show", "%s:./%s" % (c, name)))]
    return len(commits), lost


def main(argv, get=github, now=None):
    now = now or L.iso(L.utc_now())
    try:
        if argv == ["propose"]:
            p = proposal(now)
            name = L.sha256_hex(canon(p))
            save(canon(p), "proposals", name + ".json")
            print(in_words(p))
            print("\nTo allow it, post this line alone, by hand, as a comment on an issue or pull request of %s:\n\n%s%s" % (REPO, SENTENCE, name))
            return 0
        if len(argv) == 2 and argv[0] == "record":
            print("in force: policy %s" % record(argv[1], now, get))
            return 0
    except Refused as e:
        print("REFUSED: %s" % e)
        return 1
    except Unreadable as e:
        print("GitHub could not be read: %s" % e)
        return 2
    if argv == ["check"]:
        states = check(get, now)
        for pid, state in states:
            print("%s %s" % (pid, state))
        other = exchanged()
        print("%d polic%s in the log%s" % (len(states), "y" if len(states) == 1 else "ies", "; in use, but not what was approved: " + ", ".join(other) if other else ""))
        if other or any(s not in ("VERIFIED", "UNREACHABLE") for _, s in states):
            return 1
        return 2 if any(s == "UNREACHABLE" for _, s in states) else 0
    if argv == ["history"]:
        try:
            versions, lost = history()
        except Unreadable as e:
            print("CANNOT TELL: %s" % e)
            return 2
        for c in lost:
            print("%s holds a policy log that today's does not continue" % c)
        print("%d version(s) of the policy log in this branch's past, %d of them not continued" % (versions, len(lost)))
        return 1 if lost else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
