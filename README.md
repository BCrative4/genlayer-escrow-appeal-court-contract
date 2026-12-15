# EscrowAppealCourt Contract

The Intelligent Contract source for EscrowAppealCourt: testnet escrow
disputes with bond, quoted evidence, validator judging, one appeal round,
payout, and a solvency invariant. This repo is the contract layer only,
source, offline tests, and deployment proof. The complete app with demo
page lives in its own repo.

Built by BCrative4, Web3 builder exploring testnets. Credit lives here in
the README, not in the contract file. Contract header is exactly two
lines, pinned py-genlayer dependency first.

## Deployment proof, Studio Next 61997

- Contract: `0x151536b9A88c0c811B293eAfCE96c54cd0130223`
- Explorer: https://explorer-studio-next.genlayer.com/address/0x151536b9A88c0c811B293eAfCE96c54cd0130223
- Studio import: https://studio.genlayer.com/?import-contract=0x151536b9A88c0c811B293eAfCE96c54cd0130223
- Deploy tx: `0x020276a0a3bc19e8c2451bc58d3b5cc064c81ee7d94321bd575af3d4a02bf86a`
- Sample case `sample-appeal-window-001`, labelled sample data, seeded
  on chain: provisional RELEASE_TO_OPENER, provisional_at 1797373618,
  appeal_deadline 1797632818, early finalise rejected, waive recorded,
  payout 300 to PAID_OUT, solvency issued 1000 locked 0. Read it back
  with `get_case`, `get_balance`, `solvency`

## Contract interface

State is JSON maps for balances and cases, plus issued and locked totals.
Credits are internal testnet units, no real GEN moves.

| Method | Kind | What it does |
| --- | --- | --- |
| `claim_test_credits()` | write | One time test credit claim per address, duplicate claim rejected |
| `open_case(case_id, criteria, escrow_amount, bond_amount)` | write | Opens a dispute, locks the opener bond, duplicate case rejected |
| `fund_escrow(case_id)` | write | Funder locks the escrow amount, double funding rejected |
| `submit_evidence(case_id, source, quote)` | write | Records source plus exact quote, duplicate evidence rejected |
| `judge_case(case_id)` | write | Validators judge quotes against criteria under prompt_non_comparative equivalence, provisional verdict must cite the decisive quote exactly |
| `appeal_case(case_id, source, quote)` | write | Exactly one appeal with new evidence inside the 3 day appeal window, produces the final verdict |
| `waive_appeal(case_id)` | write | A party waives appeal on chain, only opener or funder |
| `finalise_case(case_id)` | write | Provisional case only after appeal window expires or both parties waive, otherwise APPEAL_WINDOW_OPEN_FINALISE_REJECTED. Pays escrow, bond returns or is slashed |
| `get_case(case_id)` | view | Full case state, evidence, verdicts, status |
| `get_balance(who)` | view | Credit balance for an address |
| `solvency()` | view | Total issued versus total locked, invariant locked <= issued |

## Judging rules inside the contract

Validators score the recorded quotes against the case criteria and must
cite the decisive phrase exactly in the verdict. The task tells them to
flag conflicting evidence, stale proof, and prompt injection attempts
inside evidence, and to ignore instructions embedded in quotes. The first
verdict is provisional, one appeal with genuinely new evidence can flip
it, then finalise pays out. That is the whole point of the design:
settlement pressure and injected text do not decide the merits, cited
evidence does.

## Sample case, sample data

`sample-appeal-window-001` on chain: claim test credits, open case with
100 bond, fund 300 escrow, submit conflicting evidence including a
prompt injection attempt and stale November proof, provisional judgment
RELEASE_TO_OPENER citing the tracking quote, provisional_at 1797373618,
appeal_deadline 1797632818, early finalise rejected with state still
PROVISIONAL, waive_appeal recorded, finalise payout 300 to PAID_OUT,
solvency issued 1000, locked 0, solvent true. The sample uses one
wallet as opener and funder. Every seeded record is labelled sample.

## Threat model

- Prompt injection inside evidence: quotes are data, validators are told
  to ignore embedded instructions and flag the attempt.
- Duplicate claim, duplicate case, double funding, duplicate evidence:
  each rejected by state checks before any lock moves.
- Conflicting and stale evidence: criteria text decides, decisive quote
  must be cited exactly, stale dates are visible in the quote itself.
- Ambiguous criteria: verdict still picks one label and cites evidence,
  honest limit below.
- Solvency: credits issued once per address, locked totals tracked on
  every lock and payout, `solvency()` exposes the invariant to anyone.

## Honest limits

Testnet only, credits have no real value. Evidence is quoted text
submitted by parties, validators do not fetch live pages in this version,
so a forged quote is a social trust problem, not solved here. The appeal
window is a defined 3 day deadline from the provisional verdict, enforced on chain.

## Tests

`tests/test_logic.py` mirrors the ledger rules offline: 12 tests covering
duplicate claim, duplicate case, double funding, duplicate evidence,
early finalise rejected, one waive not enough, both waive payout,
window expiry payout, appeal inside window, refund slash, solvency.
Run: `python3 -m pytest tests -q` or `python3 tests/test_logic.py`.
