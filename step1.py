import json, secrets, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import call, st, save

s = st()
sess = s["session"]

# 1) practice job
c, r = call("practice", {}, bearer=sess, key="pr" + secrets.token_hex(8))
print("practice", c, json.dumps(r)[:800])
job = r.get("job") or r.get("id")
s["job"] = job; save(s)

# 2) brief
c, r = call("brief", {"job": job}, bearer=sess)
print("brief", c)
json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "brief.json"), "w"), indent=1)
print(json.dumps(r)[:3000])
