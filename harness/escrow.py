#!/usr/bin/env python3
"""Escrow finish/cancel + paychan claim model, manifest-tamper demo.

Modelled from report.md: escrow needs FinishAfter or Condition;
CancelAfter must exceed FinishAfter; finish requires matching
fulfillment hash; cancel only at/after CancelAfter; paychan claims
monotonic and capped by channel balance.
"""
import hashlib

class Escrow:
    def __init__(self, finish_after=None, cancel_after=None, condition_hash=None):
        if cancel_after is None and finish_after is None:
            raise ValueError("need time")
        if cancel_after is not None and finish_after is not None and cancel_after <= finish_after:
            raise ValueError("cancel<=finish")
        if finish_after is None and condition_hash is None:
            raise ValueError("need finish or condition")
        self.fa, self.ca, self.cond = finish_after, cancel_after, condition_hash
        self.done = False
    def finish(self, now, fulfillment=None):
        if self.cond is not None:
            if fulfillment is None or hashlib.sha256(fulfillment).hexdigest() != self.cond:
                return "REJECT wrong-fulfillment"
        if self.fa is not None and now < self.fa:
            return "REJECT before-finish-after"
        self.done = True; return "ACCEPT finish"
    def cancel(self, now):
        if self.ca is None or now < self.ca:
            return "REJECT before-cancel-after"
        self.done = True; return "ACCEPT cancel"

class PayChan:
    def __init__(self, balance): self.balance, self.claimed = balance, 0
    def claim(self, amount):
        if amount <= self.claimed: return "REJECT non-monotonic-claim"
        if amount > self.balance: return "REJECT claim-exceeds-balance"
        self.claimed = amount; return "ACCEPT claim"

def main():
    cases = {}
    cond = hashlib.sha256(b"secret-preimage").hexdigest()
    cases["finish-condition"] = Escrow(finish_after=100, cancel_after=200, condition_hash=cond).finish(150, b"secret-preimage")
    print(f"case=finish-condition result={cases['finish-condition']}")
    cases["wrong-fulfillment"] = Escrow(finish_after=100, cancel_after=200, condition_hash=cond).finish(150, b"wrong")
    print(f"case=wrong-fulfillment result={cases['wrong-fulfillment']}")
    cases["finish-early"] = Escrow(finish_after=100, cancel_after=200).finish(50)
    print(f"case=finish-early now=50 finish_after=100 result={cases['finish-early']}")
    cases["cancel-early"] = Escrow(finish_after=100, cancel_after=200).cancel(150)
    print(f"case=cancel-early now=150 cancel_after=200 result={cases['cancel-early']}")
    cases["cancel-after"] = Escrow(finish_after=100, cancel_after=200).cancel(200)
    print(f"case=cancel-after now=200 result={cases['cancel-after']}")
    try:
        Escrow(finish_after=200, cancel_after=100); cases["bad-times"] = "ACCEPT"
    except ValueError: cases["bad-times"] = "REJECT cancel-not-after-finish"
    print(f"case=bad-times result={cases['bad-times']}")
    pc = PayChan(1000)
    cases["paychan-claim"] = pc.claim(400)
    print(f"case=paychan-claim amount=400 result={cases['paychan-claim']}")
    cases["paychan-nonmonotonic"] = pc.claim(300)
    print(f"case=paychan-nonmonotonic amount=300 claimed=400 result={cases['paychan-nonmonotonic']}")
    cases["paychan-exceeds"] = pc.claim(1001)
    print(f"case=paychan-exceeds amount=1001 balance=1000 result={cases['paychan-exceeds']}")
    tracked = {"report.md", "README.md", "harness/escrow.py", "evidence/harness.log"}
    shrunk = tracked - {"report.md"}
    missing = sorted(tracked - shrunk)
    cases["shrunk-manifest"] = "ABORT before-regeneration" if missing else "CONTINUE"
    print(f"case=shrunk-manifest missing={missing} result={cases['shrunk-manifest']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"finish-condition":"ACCEPT finish","wrong-fulfillment":"REJECT wrong-fulfillment",
      "finish-early":"REJECT before-finish-after","cancel-early":"REJECT before-cancel-after",
      "cancel-after":"ACCEPT cancel","bad-times":"REJECT cancel-not-after-finish",
      "paychan-claim":"ACCEPT claim","paychan-nonmonotonic":"REJECT non-monotonic-claim",
      "paychan-exceeds":"REJECT claim-exceeds-balance","shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")
if __name__ == "__main__":
    main()
