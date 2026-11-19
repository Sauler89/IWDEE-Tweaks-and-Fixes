# Compatibility audit — 19 November 2026

## Sources inspected

| Source | Exact baseline |
|---|---|
| IWDEE Tweaks and Fixes | v0.4, `main`, commit `1b034231ca919bd769d7e9f33dc6aa6d7929962b` |
| Renegade0/InfinityUI | upstream `main`, commit `6dc5c2d8a5d0bfe15402181fbfa7635d7e6fd5bd` (v1.41 commit; installer reports v1.4) |
| Sauler89/InfinityUI | user's linked fork, commit `dbf6ce9698c9963391dd9dd494875ac834df630e` |
| Skills and Abilities | supplied `Skills-and-Abilities.zip`, installer version v6.2, including its #600 feat integration |
| Attachment SHA-256 | `d0c5dcf774b243cb2d583a9fc8d219746cf9dd5c387e82f8628e29f98b017843` |

The fork's UI differences are in journal/library handling. The skill, HLA and store anchors used by this mod are present in both examined UI sources. Compatibility statements here apply to these snapshots, not unspecified future versions or every optional component combination.

## Findings and corrections in v0.4.1

| Area | Finding | Correction |
|---|---|---|
| #2 repeated skill allocation | A single UI eligibility check was followed by five native calls without checking the remaining pool, updated value or a rejected operation. | The helper checks each one-point operation separately, allows partial final batches, stops at 250 when allocating, and leaves native class/racial refund minima authoritative. |
| #2 high-level creation | Infinity UI++ parks the entire creation pool in its first skill before moving to the proficiency page. More than the first skill's byte capacity can wrap before manual allocation begins. | Park points across eligible skills with bounded values, record the exact per-skill counts and refund only those counts. If safe capacity is insufficient, restore the parked points and leave the native skill page open. |
| #2 award table | Positional assumptions could target the wrong columns after another mod extended/reordered the table. | Find START_POINTS and LEVEL_POINTS by name, including the native two-award-column layout. Preserve extra data and nonpositive sentinels. |
| #0 / S&A #600 | The feat system deliberately sets native HLA progression to 99 and hides the separate HLA button. Installing #0 afterward previously re-enabled both. | Preserve feat ownership of the advancement budget and disabled native button/progression when #600 is installed. |
| S&A #600 installed catalog | S&A snapshots HLA bindings, policies and spell metadata during installation. Later IWTF changes could leave its feat catalog stale. | After #0/#8/#1/#4, regenerate the policy portion from effective installed tables and spell metadata, preserving class/kit symbol maps. Malformed tables, duplicate actions or missing spells cause rollback. |
| #1 triple classes | Existing code could clone a stock multiclass table instead of the class's active route, losing S&A/custom rows; appends could place real abilities after the first blank end-of-list marker or duplicate already-present Mage HLAs. | Clone the active route, preserve custom additions, compact empty rows to the end, and add only missing abilities before them. Preserve the original donor substitutions when their Mage counterparts are absent. |
| HLA marker | An existing MOIWD01 marker was overwritten. | Generate it only when absent. |

The new adapter is implemented in IWTF. S&A source/runtime code and its song payloads are not replaced or redistributed. The attachment's old extended-skill UI code in `lib/functions.tpa` is commented out and was not treated as an active patch.

## Verification

- **24 regression tests passed with WeiDU 24900 and 25100.** Installer fixtures use the real upstream/fork UI.MENU sources, the supplied S&A #600 `levelup.tpa` UI patch and its #131 Skald SPL resources, with synthetic game resources around them.
- **18 TP2/TPA/dialogue files parsed successfully with both WeiDU versions.**
- The production Lua helper was compiled and executed against a native API model that intentionally permits byte wrap. Boundary tests cover values through 255, pools 0–10, partial batches, negative/native base minima, rejected operations, changed clickability and absent selections.
- Creation parking/refund was checked for **every pool from 0 through 1,200**, including conservation of points, per-skill values, repeated opens and insufficient capacity. The original first-skill parking loop reproduces byte wrap in the same model.
- Changed UI callback bodies compile as Lua. The generated S&A HLA catalog executes as Lua and has the expected class routes, prerequisite policies and new Mage abilities without duplicates.
- Reinstall/uninstall checks restore UI, awards, HLA routes and the preexisting feat catalog. Invalid UI layouts, invalid award headers, missing feat data and malformed HLA policies roll back the relevant changes.
- S&A #131's Enhanced Skald Song selector is generated and the actual `MOSKLD1A.SPL` song payload remains byte-identical. Component #9's UI patch composes with #2.

## Installation and remaining checks

1. Install Infinity UI++ first. For S&A #710/#720, install IWTF #0 (or RR variant #8) before them and skip S&A #730.
2. Install S&A's HLA additions, optional #600 feat system and #131 Skald changes before the final IWTF #1/#2/#4 pass. If #600 already exists when #0/#8 is installed, native HLA suppression is preserved and its catalog is refreshed automatically.
3. If #600 is installed/reinstalled after the final HLA changes, reinstall IWTF #1 afterward to rebuild the current catalog. Follow S&A's new-game requirement for its feat system.
4. Preserve the existing WeiDU backup directory when copying updated IWTF files into an existing installation, then use WeiDU Reinstall for the affected components.

These checks do **not** launch IWDEE. A complete game installation/executable and the user's saves were not available. Rendering, actual native C++/EEex callback behavior, character acceptance and full HLA/song gameplay still need confirmation in game. The RR variant and optional Bardic Wonders/Giant Vermin/Dye Kit gameplay were inspected/parsed but were not fully reinstalled or played in this audit. Historical screenshots and earlier in-game validation in the README refer to the previous test setup.

The skill fix prevents new overflowing allocations in the tested logic; it cannot infer or repair already-corrupted saved skill values. The 250 ceiling is an allocation guard, not a universal cap on equipment/buff-adjusted character-sheet totals. If all available skills are saturated with unspent points remaining, the helper refuses an unsafe allocation rather than discarding points or forcing completion.

Reproduction commands and the exact test scope are in [tests/README.md](../tests/README.md).
