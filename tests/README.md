# Regression checks

Run the runtime tests with Python 3 and the Lua 5.4 shared library installed:

```bash
python -m unittest discover -s tests -p test_thief_skills.py -v
```

For real WeiDU installs, supply an executable and a source UI.MENU. Optionally supply the fork UI and the extracted Skills and Abilities folder. No game files or third-party mod sources are included in this repository.

```bash
export WEIDU=/absolute/path/to/weidu
export IWTF_INFINITY_UI=/absolute/path/to/InfinityUI/infinity_ui/content/UI.MENU
export IWTF_INFINITY_UI_FORK=/absolute/path/to/fork/UI.MENU
export IWTF_SA_SOURCE=/absolute/path/to/skills-and-abilities
python -m unittest discover -s tests -v
```

The installer tests create isolated synthetic KEY/TLK/SPL/2DA/STO resources. The temporary mod copy uses lower-case paths for WeiDU 249's Linux file lookup. When S&A sources are supplied, the suite applies the actual `components/feats/levelup.tpa` UI patch and uses its actual #131 Skald spells. It models an already-installed #600 catalog; it does not install or execute the complete S&A/EEex engine runtime.

The Lua tests use the production helper and a single-point native API model that intentionally allows byte overflow. They verify conservation of points, boundary/partial operations, native-floor rejection, repeated creation opens, large-pool parking/refund and failure without enough safe skill capacity. They also reproduce the original unbounded parking overflow in that model.

These are installer and logic regressions. A real IWDEE executable, save files, full mod stack, actual rendering and native EEex callbacks require separate in-game testing.
