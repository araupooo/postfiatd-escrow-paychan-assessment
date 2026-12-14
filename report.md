# Postfiatd escrow and payment-channel assessment (gap-closed revision)

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels. Revises prior escrow/paychan pack with
independently resolvable raw/CI evidence and tamper-abort case.

## Inventory [source]

| Element | Evidence |
|---|---|
| Escrow requires CancelAfter or FinishAfter | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Escrow.cpp#L152 |
| CancelAfter must exceed FinishAfter | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Escrow.cpp#L157-L158 |
| No FinishAfter requires a Condition | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Escrow.cpp#L163-L167 |
| Condition deserialized/validated at create | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Escrow.cpp#L171-L177 |
| Non-PrefixSha256 conditions need amendment | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Escrow.cpp#L186-L189 |
| Paychan: signed claims, monotonic total, close delay | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/PayChan.cpp#L42-L51 |

## Harness [modelled]

Finish with condition, wrong fulfillment, early finish, early
cancel, cancel-after, bad times, paychan claim/non-monotonic/
exceeds-balance, manifest-tamper abort and shrunk-manifest abort
(manifest missing a tracked file) with full digests.

## Findings

1. **MEDIUM** [source] Condition escrows without FinishAfter can
   lock funds until CancelAfter if fulfillment is lost
   (Escrow.cpp#L163-L167).
2. **LOW** [source] Paychan close delay protects recipient claims
   but delays owner recovery (PayChan.cpp#L47-L51).
3. **LOW** [modelled] Monotonic claim rule prevents replay of
   older smaller claims.

Remediation: always set CancelAfter, back up fulfillments,
monitor channel expiry and claim lag.

Claim index: inventory→permalinks, cases→evidence/harness.log,
digests→evidence/SHA256SUMS verified in CI before regeneration.
