-- Each native call spends/refunds ONE point. Never multiply a stale UI check.
-- 250 deliberately leaves headroom below the engine's byte-sized skill limit.
local function findSkill(id)
    for _, skill in ipairs(chargen.thief_skill or {}) do
        if skill.id == id then return skill end
    end
end

function iwtfThiefSkillStep(add)
    local skill = (chargen.thief_skill or {})[currentChargenThiefSkill]
    if not skill or skill.id == nil then return end
    local id = skill.id
    for _ = 1, 5 do
        skill = findSkill(id)
        local value = skill and tonumber(skill.value)
        local points = tonumber(chargen.extraSkillPoints)
        if not value or not points then break end
        if not createCharScreen:IsThiefSkillPlusMinusButtonClickable() then break end
        if add and (points <= 0 or value >= 250) then break end
        createCharScreen:OnThiefSkillPlusMinusButtonClick(id, add)
        local after = findSkill(id)
        -- The engine owns racial/class minima. A rejected operation ends the
        -- batch; no further calls are made at the base value or an empty pool.
        if not after or tonumber(after.value) == value
            or tonumber(chargen.extraSkillPoints) == points then break end
    end
end

-- Infinity UI++ temporarily spends the creation pool to advance to the
-- proficiency page, where it refunds it for the visible skill controls.
-- A high-level character can have >255 points: parking all of them in the
-- first skill overflows before the player ever clicks a button.
function iwtfStageThiefSkills()
    if iwtfStagedThiefSkills and not iwtfUnstageThiefSkills() then return false end
    iwtfStagedThiefSkills = {}
    rgIwdSkillPoints = tonumber(chargen.extraSkillPoints) or 0
    for _, original in ipairs(chargen.thief_skill or {}) do
        local id, count = original.id, 0
        while id ~= nil do
            local skill = findSkill(id)
            local value = skill and tonumber(skill.value)
            local points = tonumber(chargen.extraSkillPoints)
            if not value or not points or points <= 0 or value >= 250 then break end
            createCharScreen:OnThiefSkillPlusMinusButtonClick(id, true)
            local after = findSkill(id)
            if not after or tonumber(after.value) ~= value + 1
                or tonumber(chargen.extraSkillPoints) ~= points - 1 then break end
            count = count + 1
        end
        if count > 0 then
            table.insert(iwtfStagedThiefSkills, {id = id, count = count})
        end
    end
    if (tonumber(chargen.extraSkillPoints) or 0) > 0 then
        -- Keep the native skill page open rather than wrap a saturated skill.
        iwtfUnstageThiefSkills()
        return false
    end
    return true
end

function iwtfUnstageThiefSkills()
    for _, entry in ipairs(iwtfStagedThiefSkills or {}) do
        while entry.count > 0 do
            local skill = findSkill(entry.id)
            local value = skill and tonumber(skill.value)
            if not value then return false end
            createCharScreen:OnThiefSkillPlusMinusButtonClick(entry.id, false)
            local after = findSkill(entry.id)
            if not after or tonumber(after.value) ~= value - 1 then return false end
            entry.count = entry.count - 1
        end
    end
    iwtfStagedThiefSkills = nil
    rgIwdSkillPoints = 0
    return true
end
