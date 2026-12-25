#!/usr/bin/env python3
"""Verify a ProofReceipt from public Stellar testnet data.

Usage: python3 verify.py [testnet-proof.json]
Recomputes hashes locally, fetches both transactions + account data
entries from Horizon, and checks they match. Exit 0 = verified.
"""
import base64, hashlib, json, sys, urllib.request

HORIZON = "https://horizon-testnet.stellar.org"
def get(path):
    req = urllib.request.Request(HORIZON + path, headers={"User-Agent": "ProofReceipt-verify/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
def sha(s): return hashlib.sha256(s.encode()).hexdigest()

p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "testnet-proof.json"))
checks = []
def check(name, ok): checks.append(ok); print(("PASS" if ok else "FAIL"), name)

invoice_hash = sha(json.dumps(p["receipt"], sort_keys=True))
check("invoice hash recomputes", invoice_hash == p["invoice_sha256"])
check("anchor hash recomputes", sha(invoice_hash + ":" + p["proof_sha256"]) == p["anchor_sha256"])

for label, tx_hash, acct, key, expect in [
    ("anchor", p["anchor_tx"], p["merchant_account"], f"pr_anchor_{p['receipt']['id']}", p["anchor_sha256"]),
    ("confirm", p["confirm_tx"], p["customer_account"], f"pr_confirm_{p['receipt']['id']}", p["confirm_sha256"])]:
    tx = get(f"/transactions/{tx_hash}")
    check(f"{label} tx successful on testnet", tx.get("successful") is True)
    check(f"{label} tx source is expected account", tx.get("source_account") == acct)
    data = get(f"/accounts/{acct}")["data"]
    stored = base64.b64decode(data[key]).hex() if key in data else None
    check(f"{label} manage_data value matches hash", stored == expect)

print("VERIFIED" if all(checks) else "NOT VERIFIED")
sys.exit(0 if all(checks) else 1)
