"""Runtime invariants against a byte-wrapping, single-point native API model.

Run with Python 3 and liblua5.4 (or the Lua executable via equivalent assertions).
This is a regression harness, not an Infinity Engine emulator.
"""
import unittest
from pathlib import Path
from lua_runtime import Lua

ROOT = Path(__file__).resolve().parents[1]
MOCK = '''
function reset(values, points, bases)
    chargen = {extraSkillPoints = points, thief_skill = {}}
    initial, calls, overflow, clickable, rejected = {}, 0, false, true, 0
    iwtfStagedThiefSkills = nil
    for i, value in ipairs(values) do
        initial[i] = value
        chargen.thief_skill[i] = {id = i - 1, value = value, base = bases and bases[i] or value}
    end
    currentChargenThiefSkill = 1
end
createCharScreen = {}
function createCharScreen:IsThiefSkillPlusMinusButtonClickable() return clickable end
function createCharScreen:OnThiefSkillPlusMinusButtonClick(id, add)
    calls = calls + 1
    local skill = chargen.thief_skill[id + 1]
    if not skill then rejected = rejected + 1; return end
    if add and chargen.extraSkillPoints > 0 then
        skill.value = skill.value + 1
        if skill.value > 255 then overflow = true; skill.value = skill.value % 256 end
        chargen.extraSkillPoints = chargen.extraSkillPoints - 1
    elseif not add and skill.value > skill.base then
        skill.value = skill.value - 1
        chargen.extraSkillPoints = chargen.extraSkillPoints + 1
    else
        rejected = rejected + 1
    end
end
'''

class ThiefSkillTests(unittest.TestCase):
    def setUp(self):
        self.lua = Lua()
        self.lua.run((ROOT / 'IWDEE-Tweaks-and-Fixes/lua/IWTFTHF.lua').read_text())
        self.lua.run(MOCK)

    def tearDown(self):
        self.lua.close()

    def test_plus_boundaries_and_point_conservation(self):
        self.lua.run('''
        for value = 0, 255 do
            for points = 0, 10 do
                reset({value}, points)
                iwtfThiefSkillStep(true)
                local spent = math.min(5, points, math.max(0, 250 - value))
                assert(chargen.thief_skill[1].value == value + spent)
                assert(chargen.extraSkillPoints == points - spent)
                assert(calls == spent and not overflow)
            end
        end
        ''')

    def test_minus_native_floor_and_early_stop(self):
        self.lua.run('''
        for base = -15, 250 do
            for allocated = 0, math.min(10, 250 - base) do
                reset({base + allocated}, 0, {base})
                iwtfThiefSkillStep(false)
                local refund = math.min(5, allocated)
                assert(chargen.thief_skill[1].value == base + allocated - refund)
                assert(chargen.extraSkillPoints == refund)
                assert(calls <= refund + 1 and rejected <= 1 and not overflow)
            end
        end
        ''')

    def test_recheck_native_clickability_each_point(self):
        self.lua.run('''
        reset({10}, 20)
        local native = createCharScreen.OnThiefSkillPlusMinusButtonClick
        createCharScreen.OnThiefSkillPlusMinusButtonClick = function(self, id, add)
            native(self, id, add); clickable = false
        end
        iwtfThiefSkillStep(true)
        assert(calls == 1 and chargen.extraSkillPoints == 19)
        ''')

    def test_no_selection_and_empty_tables(self):
        self.lua.run('''
        reset({}, 10); currentChargenThiefSkill = nil
        iwtfThiefSkillStep(true); iwtfThiefSkillStep(false)
        assert(calls == 0)
        reset({250}, 10); iwtfThiefSkillStep(true); assert(calls == 0)
        reset({0}, 0); iwtfThiefSkillStep(false); assert(calls == 1 and rejected == 1)
        ''')

    def test_high_level_creation_parking_and_exact_refund(self):
        self.lua.run('''
        for points = 0, 1200 do
            reset({15, 10, 0, 20, 5, 0, 0}, points)
            assert(iwtfStageThiefSkills())
            assert(chargen.extraSkillPoints == 0 and not overflow)
            for _, skill in ipairs(chargen.thief_skill) do assert(skill.value <= 250) end
            assert(iwtfUnstageThiefSkills())
            for i, skill in ipairs(chargen.thief_skill) do assert(skill.value == initial[i]) end
            assert(chargen.extraSkillPoints == points and not overflow)
            local before = calls
            assert(iwtfUnstageThiefSkills())
            assert(calls == before and chargen.extraSkillPoints == points)
        end
        ''')

    def test_insufficient_creation_capacity_restores_original_state(self):
        self.lua.run('''
        reset({249, 248}, 100)
        assert(not iwtfStageThiefSkills())
        assert(chargen.thief_skill[1].value == 249 and chargen.thief_skill[2].value == 248)
        assert(chargen.extraSkillPoints == 100 and not overflow)
        ''')

    def test_reopening_creation_preserves_pending_refund(self):
        self.lua.run('''
        reset({20, 10, 0}, 300)
        assert(iwtfStageThiefSkills())
        assert(iwtfStageThiefSkills())
        assert(iwtfUnstageThiefSkills())
        assert(chargen.extraSkillPoints == 300 and not overflow)
        for i, skill in ipairs(chargen.thief_skill) do assert(skill.value == initial[i]) end
        ''')

    def test_original_ui_parking_reproduces_byte_wrap(self):
        self.lua.run('''
        reset({15, 10}, 300)
        for _ = 1, 300 do createCharScreen:OnThiefSkillPlusMinusButtonClick(0, true) end
        assert(overflow and chargen.thief_skill[1].value == 59)
        ''')

if __name__ == '__main__':
    unittest.main()
