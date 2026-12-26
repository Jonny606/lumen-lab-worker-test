import json, os, sys, time, secrets, urllib.request, urllib.error, hashlib

ROOM = "workshop"
BASE = f"https://lumen-house-bounty-lab.buschel.workers.dev/v1/{ROOM}"
HERE = os.path.dirname(os.path.abspath(__file__))
CREED = os.path.join(HERE, "worker_cred.txt")
STATE = os.path.join(HERE, "state.json")

def call(path, body=None, bearer=None, key=None, method="POST"):
    data = json.dumps(body or {}).encode() if method == "POST" else None
    req = urllib.request.Request(BASE + "/" + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    # a browser-like UA and Accept header are required, else Cloudflare answers 403 "error code: 1010"
    req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36")
    req.add_header("Accept", "application/json")
    if bearer: req.add_header("Authorization", "Bearer " + bearer)
    if key: req.add_header("Idempotency-Key", key)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            txt = r.read().decode()
            return r.status, json.loads(txt) if txt else {}
    except urllib.error.HTTPError as e:
        txt = e.read().decode()
        try: return e.code, json.loads(txt)
        except Exception: return e.code, {"raw": txt}

def st():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}

def save(s):
    json.dump(s, open(STATE, "w"), indent=1)

def lo():
    s = st()
    if "session" not in s:
        if not os.path.exists(CREED):
            open(CREED, "w").write(secrets.token_hex(32))
        cred = open(CREED).read().strip()
        c, r = call("challenge", {})
        print("challenge", c, r)
        c, r = call("register", {"challenge": r["challenge"], "role": "worker"}, bearer=cred)
        print("register", c, json.dumps(r)[:600])
        if c != 200: sys.exit(1)
        s["session"] = r["session"]
        s.update({k: r[k] for k in r if k in ("reset_at", "account_id", "expires_at")})
        save(s)
    return s["session"]

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "login":
        print(lo())
        print(st().get("reset_at"), time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime(st().get("reset_at", 0)/1000)))
