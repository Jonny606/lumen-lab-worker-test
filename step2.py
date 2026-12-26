import json, secrets, sys, os, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import call, st, save

HERE = os.path.dirname(os.path.abspath(__file__))
s = st(); sess = s["session"]; job = s["job"]
b = json.load(open(os.path.join(HERE, "brief.json")))
lst = {x["sku"]: x["price_cents"] for x in b["catalogs"]["list"]}
chk = {x["sku"]: x["price_cents"] for x in b["catalogs"]["checkout"]}
diffs = [(k, lst[k], chk[k]) for k in lst if lst[k] != chk.get(k)]
print("diffs", diffs)
sku, lc, cc = diffs[0]
ans = {"sku": sku, "list_cents": lc, "checkout_cents": cc, "difference_cents": cc - lc}
print("answer", ans)

c, r = call("validate", {"answer": ans}, bearer=sess)
print("validate", c, json.dumps(r))

key = "sub" + secrets.token_hex(12)
c, r = call("submit", {"job": job, "answer": ans}, bearer=sess, key=key)
print("submit", c, json.dumps(r))

c, r = call("receipt", {"job": job}, bearer=sess)
print("receipt", c, json.dumps(r))

# verify the server's answer_sha256 against the compact array it documents
packed = json.dumps([ans["sku"], ans["list_cents"], ans["checkout_cents"], ans["difference_cents"]], separators=(",", ":"))
print("sha256 local", hashlib.sha256(packed.encode()).hexdigest(), "of", packed)

c, r = call("me", {}, bearer=sess)
print("me", c, json.dumps(r))
