#!/usr/bin/env python3
"""ProofReceipt — proof-of-work receipts on Stellar testnet.

Flow:
 1. Merchant anchors SHA-256(invoice || proof-of-completion) in a
    manage_data entry, with the invoice hash as transaction memo.
 2. Customer confirms by anchoring SHA-256(anchor_tx || "confirmed")
    in a manage_data entry on their own account.
 3. Anyone can verify both from the public tx hashes (see verify.py
    and index.html) — no trust in either party's screenshot needed.

Disposable Friendbot-funded TESTNET accounts; secrets generated in
memory, never written to disk. No mainnet funds, no real customer data.
"""
import hashlib, json, urllib.request
from stellar_sdk import Keypair, Network, Server, TransactionBuilder

server = Server("https://horizon-testnet.stellar.org")

def friendbot(pub):
    import time
    for attempt in range(5):
        try:
            req = urllib.request.Request(f"https://friendbot.stellar.org/?addr={pub}",
                                         headers={"User-Agent": "ProofReceipt-demo/0.1"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status
        except Exception:
            if attempt == 4: raise
            time.sleep(3)

def sha(s): return hashlib.sha256(s.encode()).hexdigest()

receipt = {
    "id": "PR-DEMO-001", "merchant": "Example Mural Co.",
    "customer": "Example Cafe", "job": "80 sq ft wall mural",
    "total_usd": 2800, "completed": "2026-12-25",
}
invoice_hash = sha(json.dumps(receipt, sort_keys=True))
proof_hash = sha("completion-photo-bytes-placeholder:" + invoice_hash)
anchor_hash = sha(invoice_hash + ":" + proof_hash)

merchant, customer = Keypair.random(), Keypair.random()
print("merchant", merchant.public_key)
print("customer", customer.public_key)
print("friendbot merchant", friendbot(merchant.public_key))
print("friendbot customer", friendbot(customer.public_key))

# 1) Merchant anchors proof-of-work receipt
acct = server.load_account(merchant.public_key)
tx = (TransactionBuilder(acct, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
      .append_manage_data_op(f"pr_anchor_{receipt['id']}", bytes.fromhex(anchor_hash))
      .add_hash_memo(bytes.fromhex(invoice_hash))
      .set_timeout(60).build())
tx.sign(merchant)
anchor_tx = server.submit_transaction(tx)["hash"]
print("anchor_tx", anchor_tx)

# 2) Customer confirms receipt
confirm_hash = sha(anchor_tx + ":confirmed:" + receipt["id"])
acct = server.load_account(customer.public_key)
tx = (TransactionBuilder(acct, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
      .append_manage_data_op(f"pr_confirm_{receipt['id']}", bytes.fromhex(confirm_hash))
      .add_hash_memo(bytes.fromhex(anchor_hash))
      .set_timeout(60).build())
tx.sign(customer)
confirm_tx = server.submit_transaction(tx)["hash"]
print("confirm_tx", confirm_tx)

out = {"network": "stellar-testnet", "receipt": receipt,
       "invoice_sha256": invoice_hash, "proof_sha256": proof_hash,
       "anchor_sha256": anchor_hash, "confirm_sha256": confirm_hash,
       "merchant_account": merchant.public_key,
       "customer_account": customer.public_key,
       "anchor_tx": anchor_tx, "confirm_tx": confirm_tx,
       "explorer": [f"https://stellar.expert/explorer/testnet/tx/{anchor_tx}",
                    f"https://stellar.expert/explorer/testnet/tx/{confirm_tx}"]}
with open("testnet-proof.json", "w") as f: json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
