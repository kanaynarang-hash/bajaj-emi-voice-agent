"""Checks the live Mesa sandbox against the seed records. Needs MESA_API_KEY in .env."""
import json, os, pathlib, urllib.error, urllib.parse, urllib.request

BASE = "https://api-production-ace1b4c4.up.railway.app/v1/bank/"
env = pathlib.Path(__file__).with_name(".env")
KEY = os.environ.get("MESA_API_KEY") or dict(
    l.strip().split("=", 1) for l in env.read_text().splitlines() if "=" in l)["MESA_API_KEY"]


def call(method, path, params, key=KEY):
    url, body = BASE + path, None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        body = json.dumps(params).encode()
    req = urllib.request.Request(url, body, method=method, headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "emi-agent-test"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


V, P, L = ("GET", "loans"), ("POST", "promise-to-pay"), ("POST", "payment-links")
S = "LN-300301"
CASES = [
    ("verify due", V, dict(loan_id=S, dob="1990-07-15"), 200, "verified", True),
    ("verify digits only", V, dict(loan_id="300301", dob="1990-07-15"), 200, "verified", True),
    ("wrong DOB", V, dict(loan_id=S, dob="1990-01-01"), 200, "verified", False),
    ("paid loan", V, dict(loan_id="LN-300302", dob="1986-02-27"), 200, "status", "paid"),
    ("overdue loan", V, dict(loan_id="LN-300303", dob="1982-09-09"), 200, "status", "overdue"),
    ("unknown loan", V, dict(loan_id="LN-999999", dob="1990-07-15"), 404, "error", "LOAN_NOT_FOUND"),
    ("promise full", P, dict(loan_id=S, promised_date="2026-12-28", amount="12450"), 200, "partial", False),
    ("promise partial", P, dict(loan_id="LN-300303", promised_date="2026-12-31", amount="5000"), 200, "partial", True),
    ("last allowed date", P, dict(loan_id=S, promised_date="2027-01-04", amount="12450"), 200, "recorded", True),
    ("date too late", P, dict(loan_id=S, promised_date="2027-01-20", amount="12450"), 409, "error", "PTP_DATE_TOO_FAR"),
    ("date in the past", P, dict(loan_id=S, promised_date="2026-12-20", amount="12450"), 422, "field", "promised_date"),
    ("promise on paid", P, dict(loan_id="LN-300302", promised_date="2026-12-28", amount="9800"), 409, "error", "LOAN_NOT_DUE"),
    ("link due", L, dict(loan_id=S, amount="12450"), 200, "expires_on", "2026-12-31"),
    ("link on paid", L, dict(loan_id="LN-300302", amount="9800"), 409, "error", "LOAN_NOT_DUE"),
]
if __name__ == "__main__":
    bad = 0
    for name, (m, path), params, code, field, want in CASES:
        got, data = call(m, path, params)
        ok = got == code and data.get(field) == want
        bad += not ok
        print("PASS" if ok else "FAIL", name, got, data.get("message"))
    got, _ = call("GET", "loans", dict(loan_id=S, dob="1990-07-15"), key="wrong")
    bad += got != 401
    print("PASS" if got == 401 else "FAIL", "wrong key", got)
    raise SystemExit(bool(bad))
