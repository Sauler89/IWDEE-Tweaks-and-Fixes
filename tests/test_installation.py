"""Real WeiDU installs over synthetic IWDEE resources and supplied UI sources.

Set WEIDU and IWTF_INFINITY_UI. Optional: IWTF_INFINITY_UI_FORK and IWTF_SA_SOURCE.
No game data is bundled. These tests do not launch the game executable.
"""
import os
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from lua_runtime import Lua

ROOT = Path(__file__).resolve().parents[1]
MOD = 'IWDEE-Tweaks-and-Fixes'
WEIDU = os.environ.get('WEIDU')
UI = os.environ.get('IWTF_INFINITY_UI')
FORK_UI = os.environ.get('IWTF_INFINITY_UI_FORK')
SA = os.environ.get('IWTF_SA_SOURCE')
HEADER = 'ABILITY ICON STRREF MIN_LEV MAX_LEVEL NUM_ALLOWED PREREQUISITE EXCLUDED_BY ALIGNMENT_RESTRICT'


class ResourceDirectory(type(Path())):
    """Follow the effective resource name; old Linux WeiDU needs lower case."""
    def __truediv__(self, name):
        candidate = Path(self) / name
        if candidate.exists():
            return candidate
        for entry in Path(self).iterdir():
            if entry.name.lower() == str(name).lower():
                return entry
        return candidate.with_name(candidate.name.lower())


def table(rows):
    return '2DA V1.0\n*\n' + HEADER + '\n' + '\n'.join(rows) + '\n'


def spell(effects=(), name=0, description=0):
    """Small valid SPL V1.0 with one extended header and optional effects."""
    result = bytearray(0x72 + 0x28 + 0x30 * len(effects))
    result[:8] = b'SPL V1  '
    struct.pack_into('<I', result, 0x08, name)
    struct.pack_into('<I', result, 0x50, description)
    struct.pack_into('<I', result, 0x64, 0x72)
    struct.pack_into('<H', result, 0x68, 1)
    struct.pack_into('<I', result, 0x6a, 0x9a)
    struct.pack_into('<H', result, 0x72 + 0x1e, len(effects))
    for index, (opcode, resource) in enumerate(effects):
        offset = 0x9a + index * 0x30
        struct.pack_into('<H', result, offset, opcode)
        result[offset + 2] = 1
        result[offset + 0x14:offset + 0x1c] = resource.encode().ljust(8, b'\x00')
    return bytes(result)


def data_rows(path):
    return [line.split() for line in path.read_text().splitlines()[3:] if line.strip()]


@unittest.skipUnless(WEIDU and UI, 'Set WEIDU and IWTF_INFINITY_UI for real installer tests')
class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='iwtf-regression-')
        self.game = Path(self.temp.name)
        self.override = ResourceDirectory(self.game / 'override')
        self.override.mkdir()
        lang = self.game / 'lang/en_us'
        lang.mkdir(parents=True)
        (self.game / 'chitin.key').write_bytes(b'KEY V1  ' + struct.pack('<4I', 0, 1, 24, 24) + b'HOWPARTY' + struct.pack('<HI', 0x3f4, 0))
        (lang / 'dialog.tlk').write_bytes(b'TLK V1  ' + struct.pack('<HII', 0, 0, 18))
        self.put('HOWPARTY.2DA', '2DA V1.0\n0\nVALUE\n0 1\n')
        shutil.copytree(ROOT / MOD, self.game / MOD, ignore=shutil.ignore_patterns('backup'))
        # WeiDU 249 on Linux requires the traditional tolower layout.
        copied = self.game / MOD
        for path in sorted(copied.rglob('*'), key=lambda path: len(path.parts), reverse=True):
            path.rename(path.with_name(path.name.lower()))
        copied.rename(copied.with_name(copied.name.lower()))
        shutil.copy(UI, self.override / 'UI.MENU')
        (self.game / 'weidu.log').write_text('~INFINITY_UI/INFINITY_UI.TP2~ #0 #0 // Infinity UI++\n')
        self.put('THIEFSKL.2DA', '2DA V1.0\n0\nSTART_POINTS LEVEL_POINTS EXTRA\nTHIEF 42 27 999\nBARD 20 15 45\nCUSTOM 0 -1 123\nDISABLED -1 -1 7\n')
        self.put('LUABBR.2DA', '2DA V1.0\n*\nVALUE\nMAGE MA0\nFIGHTER_MAGE_THIEF FT0\nFIGHTER_MAGE_CLERIC FC0\nRANGER RN0\nCLERIC_RANGER RN0\n')
        self.put('LUMA0.2DA', table(['1 GA_SPWI921 * * 1 99 1 * * *', '2 * * * * * * * * *']))
        for suffix in ('FT0', 'FC0'):
            self.put('LU' + suffix + '.2DA', table([
                '1 GA_SPCL902 * * 1 99 1 * * *',
                '2 GA_SPCL903 * * 1 99 1 * * *',
                '3 GA_SPCL908 * * 1 99 1 * * *',
                '4 AP_MO#HLA01 * * 1 99 5 * * *',
                '5 GA_SPCL918 * * 1 99 1 * * *',
                '6 GA_SPCL919 * * 1 99 1 * * *',
                '7 * * * * * * * * *',
                '8 * * * * * * * * *']))
        self.put('LURN0.2DA', table(['1 GA_SPCL922 * * 1 99 1 * * *', '2 * * * * * * * * *']))
        self.put('CLABRN01.2DA', '2DA V1.0\n****\n1 2 3\nABILITY1 **** **** ****\n')
        for res in ['SPCL904', 'SPCL908', 'SPCL922', 'SPWI920', 'SPWI921', 'SPWI922', 'SPWI923', 'SPWI924', 'SPWI925', 'SPCL928', 'SPCL929', 'SPCL930', 'MO#HLA01', 'SPCL902', 'SPCL903', 'SPCL918', 'SPCL919']:
            self.put(res + '.SPL', spell())
        item = bytearray(0x72)
        item[:8] = b'ITM V1  '
        self.put('SW1H01.ITM', bytes(item))
        self.put('MOHLA01.ITM', bytes(item))
        store = bytearray(0x9c)
        store[:8] = b'STORV9.0'
        struct.pack_into('<I', store, 0x38, 1)
        self.put('TEST.STO', bytes(store))
        shutil.copy(ROOT / MOD / '2da/LUNUMAB-IWDEE.2DA', self.override / 'LUNUMAB.2DA')

    def tearDown(self):
        self.temp.cleanup()

    def put(self, name, content):
        target = self.override / name
        target.write_bytes(content if isinstance(content, bytes) else content.encode())

    def run_weidu(self, args, success=True):
        command = [WEIDU, *args, '--no-exit-pause', '--use-lang', 'en_us', '--language', '0', '--log', 'test.DEBUG']
        result = subprocess.run(command, cwd=self.game, capture_output=True, text=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def install(self, *components, success=True):
        return self.run_weidu([f'{MOD}/{MOD}.tp2', '--force-install-list', *map(str, components)], success)

    def feats(self):
        with (self.game / 'weidu.log').open('a') as stream:
            stream.write('~SKILLS-AND-ABILITIES/SKILLS-AND-ABILITIES.TP2~ #0 #600 // 3.5 Edition Feat System\n')
        self.scripts = ResourceDirectory(self.game / 'eeex_scripts')
        self.scripts.mkdir(exist_ok=True)
        (self.scripts / 'MOF_InstalledHLA.lua').write_text("SAF_InstalledHLA={bindings={},tables={},abilities={},classSymbols={[1]='MAGE'},kitSymbols={[0]='TRUECLASS'}}\n")
        text = (self.override / 'LUNUMAB.2DA').read_text().splitlines()
        for index in range(3, len(text)):
            fields = text[index].split()
            if len(fields) >= 5:
                fields[1] = '99'
                text[index] = ' '.join(fields)
        self.put('LUNUMAB.2DA', '\n'.join(text) + '\n')
        if SA:
            (self.game / 'skills-and-abilities').symlink_to(Path(SA).resolve(), target_is_directory=True)
            wrapper = self.game / 'sa-ui.tp2'
            wrapper.write_text('BACKUP ~sa-ui-backup~\nAUTHOR ~test~\nBEGIN ~Apply real S&A feat UI patch~\nOUTER_SPRINT saf_stock_ui ~false~\nINCLUDE ~skills-and-abilities/components/feats/levelup.tpa~\n')
            self.run_weidu(['sa-ui.tp2', '--force-install-list', '0'])

    def assert_thief_ui(self):
        text = (self.override / 'UI.MENU').read_text()
        self.assertIn('iwtfThiefSkillStep(true)', text)
        self.assertIn('iwtfThiefSkillStep(false)', text)
        self.assertNotIn('OnThiefSkillPlusMinusButtonClick(chargen.thief_skill[1].id', text)
        self.assertEqual(text.count("Infinity_DoFile('IWTFTHF')"), 1)
        self.assertEqual(text.count('if not iwtfStageThiefSkills() then return end'), 1)
        self.assertEqual(text.count('if not iwtfUnstageThiefSkills() then return end'), 1)
        rows = {row[0]: row[1:] for row in data_rows(self.override / 'THIEFSKL.2DA')}
        self.assertEqual(rows['THIEF'], ['40', '25', '999'])
        self.assertEqual(rows['BARD'], ['20', '15', '45'])
        self.assertEqual(rows['CUSTOM'], ['0', '-1', '123'])
        self.assertEqual(rows['DISABLED'], ['-1', '-1', '7'])
        # Compile each changed UI callback as Lua, not just the helper file.
        lua = Lua()
        try:
            changed = 0
            for callback in re.finditer(r'(?:actionUpdate|action|onopen)\s*"([^"]*)"', text):
                body = callback.group(1)
                if re.search(r'iwtf(?:ThiefSkillStep|StageThiefSkills|UnstageThiefSkills)', body):
                    lua.compile(body)
                    changed += 1
            self.assertGreaterEqual(changed, 8)
        finally:
            lua.close()

    def test_component_2_upstream_and_reinstall_uninstall(self):
        original_ui = (self.override / 'UI.MENU').read_bytes()
        original_awards = (self.override / 'THIEFSKL.2DA').read_bytes()
        self.install(2)
        self.assert_thief_ui()
        self.install(2)
        self.assert_thief_ui()
        self.run_weidu([f'{MOD}/{MOD}.tp2', '--force-uninstall-list', '2'])
        self.assertTrue((self.override / 'UI.MENU').read_bytes() == original_ui, 'UI did not restore byte-for-byte')
        self.assertTrue((self.override / 'THIEFSKL.2DA').read_bytes() == original_awards, 'Awards did not restore byte-for-byte')
        self.assertFalse((self.override / 'IWTFTHF.lua').exists())

    @unittest.skipUnless(FORK_UI, 'Set IWTF_INFINITY_UI_FORK')
    def test_component_2_user_fork(self):
        shutil.copy(FORK_UI, self.override / 'UI.MENU')
        self.install(2)
        self.assert_thief_ui()
        self.assertIn('local text1 = Infinity_FetchString(s1.text):lower()', (self.override / 'UI.MENU').read_text())

    def test_component_2_after_actual_sa_feat_ui(self):
        self.feats()
        self.install(2)
        self.assert_thief_ui()
        if SA:
            self.assertIn('SAF_LevelUp.done()', (self.override / 'UI.MENU').read_text())

    def test_award_columns_are_found_by_name(self):
        self.put('THIEFSKL.2DA', '2DA V1.0\n0\nEXTRA LEVEL_POINTS START_POINTS\nCUSTOM 123 28 41\n')
        self.install(2)
        self.assertEqual(data_rows(self.override / 'THIEFSKL.2DA')[0], ['CUSTOM', '123', '30', '40'])

    def test_native_two_award_columns(self):
        self.put('THIEFSKL.2DA', '2DA V1.0\n0\nSTART_POINTS LEVEL_POINTS\nTHIEF 40 25\nBARD 20 15\n')
        self.install(2)
        self.assertEqual(data_rows(self.override / 'THIEFSKL.2DA'), [['THIEF', '40', '25'], ['BARD', '20', '15']])

    def test_bad_award_header_rolls_back_ui_and_helper(self):
        original = (self.override / 'UI.MENU').read_bytes()
        self.put('THIEFSKL.2DA', '2DA V1.0\n0\nBAD HEADER\nTHIEF 40 25\n')
        self.install(2, success=False)
        self.assertTrue((self.override / 'UI.MENU').read_bytes() == original, 'UI rollback changed the input')
        self.assertFalse((self.override / 'IWTFTHF.lua').exists())

    def test_unknown_ui_is_rejected_without_changes(self):
        self.put('UI.MENU', 'menu { name UNKNOWN }\n')
        original = (self.override / 'UI.MENU').read_bytes()
        self.install(2, success=False)
        self.assertTrue((self.override / 'UI.MENU').read_bytes() == original, 'UI rollback changed the input')

    def assert_triple(self):
        for suffix in ('FMC', 'FMT'):
            rows = data_rows(self.override / f'LU{suffix}.2DA')
            abilities = [row[1] for row in rows if row[1] != '*']
            self.assertEqual(len(abilities), len(set(abilities)))
            self.assertIn('AP_MO#HLA01', abilities)
            for res in ('SPCL928', 'SPCL929', 'SPCL930'):
                self.assertIn('AP_' + res, abilities)
            policies = {row[1]: row for row in rows if row[1] != '*'}
            self.assertEqual(policies['AP_SPCL929'][7], 'AP_SPCL928')
            self.assertEqual(policies['AP_SPCL930'][7], 'AP_SPCL929')
            self.assertEqual(policies['AP_MO#HLA01'][6], '5')
            for res in ('SPWI921', 'SPWI922', 'SPWI923', 'SPWI924', 'SPWI925'):
                self.assertIn('GA_' + res, abilities)
            if suffix == 'FMT':
                self.assertIn('GA_SPWI920', abilities)
            self.assertEqual(policies['GA_SPWI923'][8:], ['GA_SPWI924', 'ALL_EVIL'])
            self.assertEqual(policies['GA_SPWI924'][8:], ['GA_SPWI923', 'ALL_GOOD'])
            ended = False
            for row in rows:
                if row[1] == '*':
                    ended = True
                else:
                    self.assertFalse(ended, 'An ability follows the native end-of-list marker')

    def test_triple_tables_preserve_sa_additions_and_are_idempotent(self):
        self.install(1)
        self.assert_triple()
        before = [(self.override / f'LU{s}.2DA').read_bytes() for s in ('FMC', 'FMT')]
        self.install(1)
        self.assert_triple()
        self.assertEqual(before, [(self.override / f'LU{s}.2DA').read_bytes() for s in ('FMC', 'FMT')])

    def test_triple_uses_current_custom_route_and_repairs_late_rows(self):
        self.put('LUABBR.2DA', '2DA V1.0\n*\nVALUE\nMAGE MA0\nFIGHTER_MAGE_THIEF CUST\nFIGHTER_MAGE_CLERIC FC0\n')
        self.put('LUCUST.2DA', table([
            '1 GA_SPWI923 * * 32 99 1 * GA_SPWI924 ALL_EVIL',
            '2 AP_MO#HLA01 * * 1 99 5 * * *',
            '3 * * * * * * * * *',
            '4 AP_MO#HLA02 * * 1 99 1 * * *']))
        self.install(1)
        self.assert_triple()
        actions = [row[1] for row in data_rows(self.override / 'LUFMT.2DA')]
        self.assertIn('AP_MO#HLA02', actions)
        self.assertEqual(actions.count('GA_SPWI923'), 1)

    def test_native_hla_ui_and_progression_still_enabled_without_feats(self):
        self.install(0)
        self.assertIn('rgIsIwdHlaEnabled = true', (self.override / 'UI.MENU').read_text())
        mage = next(row for row in data_rows(self.override / 'LUNUMAB.2DA') if row[0] == 'MAGE')
        self.assertEqual(mage[1], '18')

    def test_sa_feats_keep_ownership_and_receive_refreshed_catalog(self):
        self.feats()
        before_progression = (self.override / 'LUNUMAB.2DA').read_bytes()
        self.install(0, 1, 2)
        self.assert_triple()
        self.assertEqual((self.override / 'LUNUMAB.2DA').read_bytes(), before_progression)
        text = (self.override / 'UI.MENU').read_text()
        self.assertIn('rgIsIwdHlaEnabled = false', text)
        self.assertNotIn('rgIsIwdHlaEnabled = true', text)
        lua = Lua()
        try:
            lua.run((self.scripts / 'MOF_InstalledHLA.lua').read_text())
            lua.run("""
            assert(SAF_InstalledHLA.bindings.MAGE == 'LUMA0.2DA')
            assert(SAF_InstalledHLA.bindings.FIGHTER_MAGE_THIEF == 'LUFMT.2DA')
            assert(SAF_InstalledHLA.classSymbols[1] == 'MAGE')
            assert(SAF_InstalledHLA.kitSymbols[0] == 'TRUECLASS')
            local found = {}
            for _, row in ipairs(SAF_InstalledHLA.tables['LUFMT.2DA'].entries) do
                found[row.action] = (found[row.action] or 0) + 1
            end
            assert(found.GA_SPWI920 == 1 and found.AP_SPCL930 == 1 and found['AP_MO#HLA01'] == 1)
            assert(SAF_InstalledHLA.abilities.GA_SPWI920.spell_available)
            """)
        finally:
            lua.close()

    def test_missing_feat_catalog_fails_and_rolls_back(self):
        self.feats()
        (self.scripts / 'MOF_InstalledHLA.lua').unlink()
        original = (self.override / 'UI.MENU').read_bytes()
        self.install(0, success=False)
        self.assertTrue((self.override / 'UI.MENU').read_bytes() == original, 'UI rollback changed the input')

    def test_feat_catalog_and_routes_restore_on_uninstall(self):
        self.feats()
        (self.override / 'MOHLA01.ITM').unlink()
        original_catalog = (self.scripts / 'MOF_InstalledHLA.lua').read_bytes()
        original_routes = (self.override / 'LUABBR.2DA').read_bytes()
        self.install(1)
        self.assert_triple()
        self.run_weidu([f'{MOD}/{MOD}.tp2', '--force-uninstall-list', '1'])
        self.assertTrue((self.scripts / 'MOF_InstalledHLA.lua').read_bytes() == original_catalog)
        self.assertTrue((self.override / 'LUABBR.2DA').read_bytes() == original_routes)

    def test_bad_hla_policy_rolls_back_catalog_and_ui(self):
        self.feats()
        original_catalog = (self.scripts / 'MOF_InstalledHLA.lua').read_bytes()
        original_ui = (self.override / 'UI.MENU').read_bytes()
        self.put('LUMA0.2DA', table(['1 GA_SPWI921 * * invalid 99 1 * * *']))
        self.install(0, success=False)
        self.assertTrue((self.scripts / 'MOF_InstalledHLA.lua').read_bytes() == original_catalog)
        self.assertTrue((self.override / 'UI.MENU').read_bytes() == original_ui)

    def test_skald_131_resources_and_song_payload_are_preserved(self):
        if not SA:
            self.skipTest('Set IWTF_SA_SOURCE')
        with (self.game / 'weidu.log').open('a') as stream:
            stream.write('~SKILLS-AND-ABILITIES/SKILLS-AND-ABILITIES.TP2~ #0 #131 // Skald\n')
        skald = Path(SA) / 'spl/kits'
        shutil.copy(skald / 'moskld01.SPL', self.override / 'MOSKLD01.SPL')
        shutil.copy(skald / 'moskld1A.SPL', self.override / 'MOSKLD1A.SPL')
        self.put('SPCL920.SPL', spell([(251, 'SONGEFF')]))
        self.put('SONGEFF.SPL', spell())
        selector = bytearray(spell([(251, 'BASESONG')]))
        # Native selectors have a global protection effect naming themselves.
        struct.pack_into('<H', selector, 0x70, 1)
        struct.pack_into('<H', selector, 0x72 + 0x20, 1)
        selector.extend(bytes(0x30))
        selector[0x9a + 0x30:0x9a + 0x60] = selector[0x9a:0x9a + 0x30]
        struct.pack_into('<H', selector, 0x9a, 206)
        selector[0x9a + 0x14:0x9a + 0x1c] = b'#BARD1\x00\x00'
        self.put('#BARD1.SPL', bytes(selector))
        payload = (self.override / 'MOSKLD1A.SPL').read_bytes()
        self.install(4)
        self.assertTrue((self.override / 'IWTFSK7.SPL').exists())
        self.assertEqual((self.override / 'MOSKLD1A.SPL').read_bytes(), payload)
        self.assertIn(b'IWTFSK7', (self.override / 'MOSKLD01.SPL').read_bytes())

    def test_store_ui_patch_composes_with_thief_patch(self):
        self.install(2, 9)
        text = (self.override / 'UI.MENU').read_text()
        self.assertIn('iwtfCanStealSelectedItems()', text)
        self.assert_thief_ui()

if __name__ == '__main__':
    unittest.main()
