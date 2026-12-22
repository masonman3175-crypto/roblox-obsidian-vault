-- Pure geometry in the bay's local ground plane. +x along row, +y across.
-- Inputs are trusted server measurements, never remote arguments.
local Judge = {}

function Judge.evaluate(x, y, angle, length, width, reach, gap, depth, speed, charge, negativeReady, positiveReady)
    local c, s = math.cos(angle), math.sin(angle)
    local ac, as = math.abs(c), math.abs(s)
    -- Projection of all four corners of the footprint onto the two bay axes.
    local longMargin = gap / 2 - math.abs(x) - (length * ac + width * as) / 2
    local crossMargin = depth / 2 - math.abs(y) - (width * ac + length * as) / 2
    local fits = longMargin >= 0 and crossMargin >= 0
    local aligned = ac >= math.cos(math.rad(20))
    local powered = speed >= 12 and charge >= 0.45

    -- Sweep the central strip of each bumper out to the corresponding inner face.
    -- Include shallow overlaps at release. Don't reach backwards through a target.
    local function touches(direction)
        if not powered or ac < 0.5 then return false end
        local side = if direction * c > 0 then 1 else -1
        if (side == 1 and not positiveReady) or (side == -1 and not negativeReady) then return false end
        local distance = (side * gap / 2 - x) / (direction * c)
        if distance < 0 or distance > reach / 2 then return false end
        return math.abs(y + distance * direction * s) <= depth / 2
    end

    local front, rear = touches(1), touches(-1)
    local result = "miss"
    if front and rear and fits and aligned then
        result = "double"
    elseif front or rear then
        result = "graze"
        if front and rear then
            front = x * c >= 0
            rear = not front
        end
    end
    return result, front, rear, longMargin, crossMargin
end

return Judge
