import json, sys, os, secrets, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import call, st

s = st(); sess = s["session"]
out = {}

def show(tag, c, r):
    print("==", tag, c, json.dumps(r)[:700])
    out[tag] = [c, r]

# wrong sign: validate does not enter the competition
show("validate_wrong_sign", *call("validate", {"answer": {"sku": "KIT-17", "list_cents": 1800, "checkout_cents": 2000, "difference_cents": -200}}, bearer=sess))
show("validate_extra_field", *call("validate", {"answer": {"sku": "KIT-17", "list_cents": 1800, "checkout_cents": 2000, "difference_cents": 200, "note": "x"}}, bearer=sess))
show("receipt_bad_job", *call("receipt", {"job": "00000000-0000-0000-0000-000000000000"}, bearer=sess))
show("lookup_unknown", *call("lookup", {"key": "nosuchkey_" + secrets.token_hex(4)}, bearer=sess))
show("jobs_get_query", *call("jobs?min_net=0", None, bearer=sess, method="GET"))
show("me_no_auth", *call("me", {}, bearer=None))
