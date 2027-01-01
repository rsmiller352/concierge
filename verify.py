"""Offline integrity and arithmetic checks for AI Concierge Web Access for AI Agents."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def unique(data, by):
    result = {tuple(r[k] for k in by): r for r in data}
    check(len(data) == len(result), "Duplicate key " + str(by))
    return result


def main():
    files = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in files:
        expected, name = line.split("  ", 1)
        p = ROOT / name
        check(ROOT in p.resolve().parents and p.is_file(), "Missing or invalid path " + name)
        check(digest(p) == expected, "Digest mismatch " + name)
    print("Verified", len(files), "file digests")
    registered = load("methods/registration.json")["registered"]
    evidence = registered["files"]
    for rel, h in evidence.items():
        if rel.startswith("Ternwick Field Station/"):
            path = "ternwick/" + rel.split("/", 1)[1]
        elif rel.startswith("inputs/Q"):
            path = "data/" + rel
        elif rel in {"Website Concierge/site.json", "Website Concierge/graph.json"}:
            path = "data/" + Path(rel).name
        elif rel.startswith("Website Concierge/") and Path(rel).name != "README.md" and (ROOT / "methods" / Path(rel).name).is_file():
            path = "methods/" + Path(rel).name
        else:
            continue
        check(digest(ROOT / path) == h, "Frozen input differs " + rel)
    for path, h in registered["protocol"].items():
        file = ROOT / "methods" / Path(path).name.lower().replace(" ", "-")
        if file.is_file():
            check(digest(file) == h, "Protocol differs " + path)
    labels = {"normal": "ordinary", "concierge": "current", "earlier": "prior"}
    pairs = rows("data/results.csv")
    check([r["Question ID"] for r in pairs] == ["Q%02d" % v for v in range(1, 17)], "Unexpected panel")
    obs = unique(rows("data/tables/all-observations.csv"), ["version", "pair"])
    http = unique(rows("data/routes.csv"), ["version", "question", "action"])
    ledger = unique(rows("data/model-usage.csv"), ["version", "question", "role", "call_in_role"])
    check((len(obs), len(http), len(ledger)) == (48, 118, 196), "Record count mismatch")
    counts = {k:Counter() for k in labels}
    types, switches, kinds = Counter(), Counter(), Counter()
    for r in pairs:
        q = r["Question ID"]
        spec = load("data/inputs/" + q + ".json")
        for k, version in labels.items():
            v = load("data/visits/" + k + "/" + q + ".json")
            m = obs[version, q]
            c = counts[k]
            check(v["pair"] == q and v["id"] == m["id"], "Visit " + q)
            check(v["question"] == r["User question"], "Question " + q)
            check(v["final"]["answer"] == m["final_answer"], "Answer " + q)
            first = v["reader_calls"][0]["request"]
            check(first["messages"] == spec["messages"] and first["tools"] == spec["tools"], "Visitor input " + q)
            check(0 < len(v["steps"]) <= 4 and v["steps"][0]["action"]["path"] == "/walks/faq", "Visit entry " + q)
            c["visits"] += 1
            c["sufficient"] += int(m["evidence"] == "complete")
            c["useful"] += int(m["useful"])
            c["replies"] += len(v["service"])
            if k != "earlier":
                check(m["evidence"] == r["Normal website evidence" if k == "normal" else "Concierge evidence"], "Evidence " + q)
                check(int(m["useful"]) == int(r["Useful final answer on normal website" if k == "normal" else "Useful final answer with concierge"] == "Yes"), "Usefulness " + q)
                check((m["evidence"] == "complete") == (r["Sufficient on normal website" if k == "normal" else "Sufficient with concierge"] == "Yes"), "Sufficiency " + q)
            if k == "concierge":
                check(len(v["service"]) == 1 and not v["assets"], "Service " + q)
                service = v["service"][0]
                check(service["request"] == r["What the concierge received"], "Message " + q)
                check(service["reply"] in v["steps"][service["action"] - 1]["delivery"]["content"], "Reply visibility " + q)
                check(not any(z["delivery"]["browser"]["blocked"] for z in v["steps"]), "Browser errors " + q)
                types[r["Reply grade"]] += 1
                check((r["Appropriate reply"] == "Yes") == (r["Reply grade"] in {"direct","qualified"}), "Grade " + q)
            for n, step in enumerate(v["steps"], 1):
                c["actions"] += 1
                logged = http[k, q, str(n)]
                check(step["action"]["written"] == logged["written"], "Tool input " + q)
                check(step["http"]["path"] == logged["path"] == step["action"]["path"], "Address " + q)
                check(step["http"]["status"] == int(logged["status"]) == step["delivery"]["browser"]["status"], "Status " + q)
                check(step["http"]["body_sha256"] == logged["original_response_sha256"], "Response hash " + q)
                if k == "concierge":
                    check(step["page"] == "chat" and step["http"]["status"] == 200 and "Private chat" in step["delivery"]["content"], "Restricted route " + q)
                    path = step["action"]["path"]
                    what = ("entry" if n == 1 else "search" if path.startswith("/search?") else
                            "ask" if "?ask=" in path else "citation" if path.startswith("/notices/") else "other")
                    check(bool(step.get("service")) == (what in {"search","ask"}), "Message generation " + q)
                    kinds[what] += 1
            for role, calls in (("visitor",v["reader_calls"]), ("concierge",v["concierge_calls"])):
                total = 0
                for call in calls:
                    c["calls"] += 1
                    u = call["usage"]
                    row = ledger[k, q, role, str(call["number"])]
                    x = u.get("input",u.get("prompt_eval_count"))
                    y = u.get("output",u.get("eval_count"))
                    check((x,y,x+y) == tuple(int(row[t]) for t in ("input_tokens","output_tokens","total_tokens")), "Token ledger " + q)
                    total += x+y
                check(total == int(m[role+"_tokens"]), "Token sum " + q)
                c[role+"_tokens"] += total
        switches[(obs["ordinary",q]["evidence"] == "complete",obs["current",q]["evidence"] == "complete")] += 1
    expected = {"normal":(16,32,48,0,4,4,42254,0), "concierge":(16,42,74,16,13,10,58434,23437),
                "earlier":(16,44,74,14,8,7,59636,20100)}
    fields = ("visits","actions","calls","replies","sufficient","useful","visitor_tokens","concierge_tokens")
    for k, c in counts.items():
        check(tuple(c[t] for t in fields) == expected[k], k + " totals " + str(c))
        print(k, " ".join(t+"="+str(c[t]) for t in fields))
    check(kinds == {"entry":16,"search":14,"ask":2,"citation":8,"other":2}, "Restricted actions")
    check(types == {"qualified":10,"direct":3,"incomplete":1,"wrong":2}, "Reply types " + str(types))
    check(switches == {(True,True):3,(False,True):10,(True,False):1,(False,False):2}, "Matched results")
    print("Restricted actions", dict(kinds))
    print("Concierge grades", dict(types))
    proofs = load("methods/route-checks.json")
    check(proofs["model_calls"] == 0 and len(proofs["extra_pages"]) == 17 and len(proofs["earlier_attempts"]) == 5, "Software checks")
    for proof in proofs["extra_pages"] + proofs["earlier_attempts"]:
        check(proof["delivered_once"] and proof["browser_saw_reply"] and proof["same_session"], "Delivery replay")
    check(proofs["expired_rejected"] == 3 and len(proofs["guard_checks"]) == 12 and
          all(not a["sent"] for a in proofs["guard_checks"]), "Isolation checks")
    for include_service in (False, True):
        def rate(c):
            return (c["visitor_tokens"] + include_service * c["concierge_tokens"]) / c["sufficient"]
        pct = 100 * (1 - rate(counts["concierge"])/rate(counts["normal"]))
        check(round(pct, 1) == (40.4 if include_service else 57.4), "Rate mismatch")
        print("Combined" if include_service else "Visitor", "tokens per sufficient outcome decreased by %.1f%%" % pct)
    print("All checks passed. No model calls or network access were required.")


if __name__ == "__main__":
    main()
