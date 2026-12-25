# ProofReceipt

**Proof-of-work receipts anyone can verify — anchored on Stellar.**

Local service work runs on trust: a photo of the finished mural, a texted
invoice, a screenshot. Screenshots can be faked and timestamps argued over.
ProofReceipt turns a completed job into a public, timestamped receipt:

1. **Anchor** — the merchant hashes the invoice + proof of completion
   (e.g. photo bytes) and anchors `SHA-256(invoice_hash : proof_hash)` in a
   Stellar `manage_data` entry, invoice hash as the tx memo.
2. **Confirm** — the customer anchors `SHA-256(anchor_tx : "confirmed" : id)`
   on their own account. Two parties, two signatures, one receipt.
3. **Verify** — anyone with the tx hashes checks both against Horizon in
   seconds (`verify.py` or the static page in `index.html`). No account,
   no API key, no trusting either party.

Only hashes go on-chain; invoices and photos stay off-chain with the parties.

## Live testnet proof (2026-12-25)

Demo receipt `PR-DEMO-001` — 80 sq ft wall mural, $2,800 (example data):

- Anchor tx: [`170762a7…a29a02`](https://stellar.expert/explorer/testnet/tx/170762a7c1dfd6fe07d24279c87b8ca7480aebc206f7f232263a382030a29a02)
- Confirm tx: [`3bbacc1e…02e47f`](https://stellar.expert/explorer/testnet/tx/3bbacc1e8cde59070da2f0798b2e2953fbf1b331f133a0e4a0f94d344a02e47f)
- Merchant: `GAQQPI2QIDKJUA35CKNMHJM34EHJ6MNRPPKICJ4AB264O7CLZ5T2UM5G`
- Customer: `GDGR4RZXYOUD3INZ46OXODYTLFWCH7XG3FALQPKEIWZOSTVF2B5LGXMO`
- Full hashes/accounts: [`testnet-proof.json`](testnet-proof.json)

`verify.py` re-checks all of it against Horizon: **8/8 PASS, VERIFIED**.

## Run it

```bash
pip install stellar-sdk
python3 proofreceipt_demo.py   # new disposable testnet accounts + anchor + confirm
python3 verify.py              # verify testnet-proof.json against Horizon
# verifier page: open index.html, paste either tx hash
```

Secrets are generated in memory and never written to disk. Testnet only;
Friendbot funds the demo accounts.

## Honest status

Solo self-taught founder, AI-assisted build, pre-revenue, no users yet.
Testnet demo with example data; not audited. Roadmap: Soroban receipt
registry contract, QR-code receipts for customers, pilot with local
service merchants. Sister project to PaidOnProof (milestone escrow);
ProofReceipt is the standalone verification layer.

---
Built with heavy lifting by **Lotus**, Hilko's AI agent (Muse) — design, code, deployment, testing, and submission prep, under Hilko's direction.
