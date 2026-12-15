# Changelog

## v1.1.0, 2026-12-16

- Appeal window guard after steward review: provisional_at and
  appeal_deadline, 3 days, from gl.message.datetime, waive_appeal for
  both parties, provisional finalise rejected before window expiry or
  both waivers, appeal closed after window.
- Redeployed Studio Next 61997 at
  `0x151536b9A88c0c811B293eAfCE96c54cd0130223`, deploy tx
  `0x020276a0a3bc19e8c2451bc58d3b5cc064c81ee7d94321bd575af3d4a02bf86a`.
- Sample `sample-appeal-window-001` to PAID_OUT via waive path, early
  finalise proven rejected on chain, labelled sample data.
- 12 offline logic tests.

## v1.0.0, 2026-12-15

- First contract repo release for EscrowAppealCourt, source and tests
  split out as the contract layer with deployment proof.
- Contract live on Studio Next 61997 at
  `0x2DEd43B57450ff6b9B0F640CC7F5DC6D0bEBBd9F`, deploy tx
  `0x3094c6819845e0a918e3d95fabb0413dd789f8f87f585739b9cdaf64f281806d`.
- Bond lock, escrow funding, source plus exact quote evidence with
  duplicate rejection, provisional judging with decisive quote citation,
  one appeal, finalise payout, bond return or slash, solvency view.
- Sample case `sample-delivery-001` seeded on chain to PAID_OUT,
  labelled sample data.
- 8 offline logic tests, MIT license.
