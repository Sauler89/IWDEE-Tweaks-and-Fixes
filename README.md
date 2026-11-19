# IWDEE Tweaks and Fixes

**Stable release v0.4.1**

A WeiDU mod for **Icewind Dale: Enhanced Edition** that adds selected BG2-style features, compatibility fixes and convenience tweaks, with a focus on **Infinity UI++** and modded IWDEE installations.

## Screenshots

In-game screenshots from the validated IWDEE v2.7.3.0 test setup using Infinity UI++ and Skills and Abilities #710/#720.

<p align="center">
  <img src="screenshots/6.jpg" width="49%" alt="ABILITIES button on the IWDEE level-up screen">
  <img src="screenshots/2.jpg" width="49%" alt="Mage HLA selection screen">
</p>

<p align="center">
  <img src="screenshots/1.jpg" width="49%" alt="Mage level 9 spellbook with selected HLAs">
  <img src="screenshots/3.jpg" width="49%" alt="High-level abilities available in game">
</p>

<p align="center">
  <img src="screenshots/4.jpg" width="49%" alt="Custom-kit HLA selection and descriptions">
  <img src="screenshots/5.jpg" width="49%" alt="Custom-kit HLA selection with prerequisites and multiple picks">
</p>

<p align="center">
  <img src="screenshots/7.jpg" width="75%" alt="Icewind Dale Enhanced Edition v2.7.3.0">
</p>

## Components

### 0. Enable BG2-style HLAs in IWDEE
Enables the BG2-style HLA level-up interface already present in Infinity UI++ and applies the compatibility fixes needed for IWDEE.

The installer offers two mutually exclusive variants:

- **Standard:** normal BG2-style HLA support.
- **Rogue Rebalancing Thief HLA Revisions:** also applies RR-style Thief/Bard shared HLA revisions while preserving compatible custom-kit HLA tables, including ZS Shadowdancer Overhaul's separate custom HLA set.

Also includes Ranger Tracking cleanup and the tested Bardic Wonders vanilla Bard/Paladin HLA routing repair.

**Requires:** IWDEE + Infinity UI++.

### 1. Expanded Triple-Class HLA Tables
Gives **Fighter/Mage/Thief** and **Fighter/Mage/Cleric** dedicated HLA tables with additional high-level Mage abilities while keeping the Extra 6th/7th/8th-Level Spell HLAs.

- **F/M/C gains:** Improved Alacrity, Dragon's Breath, Planetar/Dark Planetar, Comet.
- **F/M/T gains:** Energy Blades, Improved Alacrity, Dragon's Breath, Planetar/Dark Planetar, Comet.

An XP-cap removal is recommended for normal access to the highest-level abilities.

### 2. Thief Skill Points in Multiples of Five
Makes Thief skill assignment work in steps of **up to 5 points**, checking the remaining pool, the native minimum and a conservative **250-point allocation ceiling** after each single-point operation. A partial step spends the final 1–4 points or stops at the ceiling.

Also fixes Infinity UI++'s temporary creation-screen allocation: large point pools are distributed across eligible skills and refunded exactly on the proficiency page, rather than overflowing the first skill. `THIEFSKL.2DA` awards are rounded by their named columns; negative sentinel values and other columns are preserved.

Prevents new allocation overflows; it does not reconstruct skill values already corrupted in a saved character. If every available skill has reached the ceiling and the pool still exceeds capacity, creation remains on the skill page instead of forcing an overflowing allocation.

**Do not combine with:** SCS #4115.

### 3. Remove Summoning Cap for Celestials
Raises the `CELESTIAL` limit in `SUMMLIMT.2DA` to `999`, allowing multiple active Planetars/Devas.

**Do not combine with:** Tweaks Anthology #2340.

### 4. Make Enhanced Bard Song Switchable
Adds **Enhanced Bard Song** as a seventh selectable Bard Song and lets it switch normally with IWDEE's existing songs.

Supports Bardic Wonders' revised song mechanics and Skills and Abilities #131's Enhanced Skald Song when those mods are installed first.

Validated in game, including switching, effects, cooldown behavior and portrait icons.

### 5. Extend Bardic Wonders Revised Bard Song Mechanics to IWDEE Classic Songs
**Optional.** Extends Bardic Wonders' **Revised Bard Song Mechanics** to IWDEE's six classic selectable Bard Songs while preserving their existing effects.

**Requires:** Bardic Wonders Revised Bard Song Mechanics installed first.

Validated in game with all six classic songs, including switching, cooldown behavior and the optional Bardic Wonders overhead visual.

### 6/7. Rework Giant Insect as IWD2-Style Giant Vermin
Replaces Giant Insect's random result with the **Icewind Dale II Giant Vermin progression**:

| Caster level | Summon |
|---:|---|
| 7-8 | Fire Beetle |
| 9-10 | Beetle |
| 11-12 | Bombardier Beetle |
| 13-14 | Boring Beetle |
| 15+ | Rhinoceros Beetle |

Choose one variant:

- **#6 IWDEE-Balanced:** summons 2 / 3 / 2 / 2 / 1 beetles across the five tiers.
- **#7 IWD2-Faithful:** summons one beetle at every tier.

Uses IWD2-inspired duration and creature progression while building the actual resources from IWDEE files.

Structurally validated with WeiDU 24900; focused in-game testing confirmed the intended level-scaled summon counts and that summons appear on spell completion rather than at casting time zero.

### 9. Enable Store Stealing
Restores store stealing in IWDEE through Infinity UI++.

- Thieves and compatible Thief kits can use **STEAL**; non-Thieves cannot.
- Supports single-item stealing, multiple selected items and selectable quantities from stacks such as ammunition.
- Preserves each store's original **Stealing Difficulty**, including stores intentionally impossible to rob.
- Failed thefts keep the engine's normal merchant consequences.

**Requires:** Infinity UI++ installed first. Install #9 after mods that add or replace retail `.STO` files if you want those stores included.

### 10. Chromatic Dye Kit
Adds a reusable **Chromatic Dye Kit** to Pomab's store in Easthaven. Right-click the item in the inventory and choose **Customize** to recolor character palette ranges that are normally unavailable from the inventory screen.

- Supports **Metal / buckles / decorations**, **Skin**, **Leather / straps / robe trim**, **Armor / major robe trim**, and **Hair**.
- Makes all **115 native IWDEE palette gradients** available for each supported range, grouped into readable color families.
- Automatically removes the previous Dye Kit effect on the same range before applying a new one, so permanent color effects do not accumulate.
- Includes **Restore Hair Base Color**, **Restore Skin Base Color**, and **Restore All Base Colors**. Restoring Hair or Skin returns the underlying base color and restores normal use of the corresponding Appearance color slider.

## Install / compatibility notes

- Install **Infinity UI++ first**.
- Install class/kit overhauls before component #0 if you want their final HLA tables detected.
- Skills and Abilities **#710/#720** are supported; skip **#730** when using component #0. Install #0 before #710/#720 to provide their IWDEE HLA marker, then install #1 after the HLA additions to preserve the final class tables.
- The attached S&A v6.2 build's **3.5 Edition Feat System (#600)** is supported. When #600 is already installed, #0 preserves its disabled native HLA progression/button and #0/#1/#4 refresh its installed HLA catalog. Components #1/#4 also recognize #600 when the older HLA marker is absent.
- If #600 is installed or reinstalled after the HLA changes, reinstall #1 after it to refresh the final HLA catalog. The feat system's own requirement to start a new game still applies.
- Component #1 clones each triple class's active HLA route, preserves S&A/custom additions, avoids duplicate new abilities and moves empty end-of-list rows after all real abilities.
- If using Skills and Abilities #131, install it before component #4.
- Bardic Wonders is optional for the mod as a whole; it is required only for component #5.
- Install component #4 after mods that alter Bard Song selectors or `SPCL920.SPL`.
- Install component #9 after mods that add or replace retail stores.
- To update an existing installation, keep the existing WeiDU `backup` directory, copy in the updated mod files and use WeiDU's Reinstall option for the affected components. Reinstall #0 (or variant #8), #1 and #2 when present; reinstall #4 after S&A #131 if that integration is used.
- The [compatibility audit](docs/compatibility-audit-2026-11-19.md) identifies the source revisions, verification results and remaining in-game checks. See `CHANGELOG.txt` for version history and `THIRD_PARTY.md` for detailed credits and attribution.

## Credits and attribution

- **Skills and Abilities**, by Grammarsalad and morpheus562.
- **Tweaks Anthology** / The Gibberlings Three.
- **Sword Coast Stratagems**, by David Wallace.
- **IWDification**, by CamDawg and DavidW.
- **Bardic Wonders** / The Artisan's Corner.
- **Rogue Rebalancing**, by aVENGER.
- **ZS Shadowdancer Overhaul**, by szaumoor / Kaelyn.
- **lefreut / EEUITweaks**, for the sequential multi-item store-stealing approach used as a reference for component #9.
- **Infinity UI++**.
- **WeiDU** and the Infinity Engine modding community.
- **Icewind Dale II Giant Vermin**, used as a mechanical reference for components #6/#7.

See `THIRD_PARTY.md` for detailed attribution and licensing information.
