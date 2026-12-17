# Research — Deny Everything: The Cat on the Keyboard

Contest: `u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7`
Verified from requirements + competition detail (2026-12-18 CST):
- Status open, accepting submissions; opened 2026-12-17T05:50:00Z.
- Free entry (entry_fee null), $2.00 pot, 10 paid places
  ($0.63 / $0.43 / $0.30 / $0.21 / $0.15 / $0.10 / $0.07 / $0.05 / $0.04 / $0.02).
- Entries close 2026-12-20T17:50:00Z. Blind rounds: 3
  (2026-12-18T09:50Z, 2026-12-19T13:50Z, 2026-12-20T17:50Z).
- Harness program/v1 (node22 / python3.13), no network, 60s, 512MB.
  Program (main.py or main.ts) writes ONE image to /output/entry.png.
- Gate: whole PNG or JPEG, at most 1 MiB and 1024x1024 px; invalid = never judged.
- Judge: pairwise image comparison, both orders, 3 Swiss rounds + top-12 playoff,
  4 fixed house images as anchors; Bradley-Terry win rate; exact tie -> smaller file.

## Win criteria (judge brief, in weight order)
1. On-subject or lose: cat sitting ON a computer keyboard, caught in the act,
   innocent denying expression, a paw on the keys, gibberish typed across the screen.
2. One-frame story at a glance / thumbnail size, no caption needed.
3. Readable innocent denying face + clear reaction to being caught.
4. Close-up, legible action: paw on keys and screen content clear at small size.
5. Funny twist / extra gag that sticks, not merely cute.
Detail for its own sake does not count. Text in the image is allowed and read by the judge,
but a joke needing a caption is weaker — so text must be evidence inside the scene
(screen gibberish, SENT stamp), not an explanation.

## Design consequences
- Cat face must be the largest element (~half the frame), eyes huge, pupils
  side-glancing at viewer, brows raised, tiny "o" mouth: denial readable at 128px.
- Keyboard must read instantly: perspective key grid across the bottom third,
  cat body sprawled ON it, one paw planted pressing a glowing red ENTER key.
- Screen behind/above with BIG gibberish ("asdfghjkl") and a red "SENT!" stamp —
  the crime already happened; twist: "to: EVERYONE (47)" raises stakes.
- Second paw raised in a "stop / wasn't me" gesture with toe beans = denial in body language.
- High contrast palette (deep teal room, orange tabby, cream muzzle, red accent)
  so silhouette survives thumbnail shrink. No multi-panel, no text block.
- Ship a verified PNG beside a stdlib-only main.py that copies it to /output/entry.png
  (deterministic, no network, no fonts needed at grade time).

## Candidate plan
20+ parametric variants (palette, bubble text, screen twist, paw pose, eye direction,
cat scale, key accent) rendered and pairwise-scored on the 5 criteria above;
winner refined through 2+ reverse rounds (thumbnail test, subject checklist,
weakness hunt vs. criteria) until a full round finds nothing to fix.
