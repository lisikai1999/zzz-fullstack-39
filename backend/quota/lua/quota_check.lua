-- Quota Check and Increment (atomic)
-- KEYS[1] = daily quota key
-- KEYS[2] = monthly quota key
-- ARGV[1] = daily_limit
-- ARGV[2] = monthly_limit
-- ARGV[3] = daily_ttl
-- ARGV[4] = monthly_ttl
local daily_key = KEYS[1]
local monthly_key = KEYS[2]
local daily_limit = tonumber(ARGV[1])
local monthly_limit = tonumber(ARGV[2])
local daily_ttl = tonumber(ARGV[3])
local monthly_ttl = tonumber(ARGV[4])

local daily_used = tonumber(redis.call('GET', daily_key) or "0") or 0
if daily_used >= daily_limit then
    return {0, 1, daily_used, 0}
end

local monthly_used = tonumber(redis.call('GET', monthly_key) or "0") or 0
if monthly_used >= monthly_limit then
    return {0, 2, 0, monthly_used}
end

local new_daily = redis.call('INCR', daily_key)
if new_daily == 1 then
    redis.call('EXPIRE', daily_key, daily_ttl)
end

local new_monthly = redis.call('INCR', monthly_key)
if new_monthly == 1 then
    redis.call('EXPIRE', monthly_key, monthly_ttl)
end

return {1, 0, new_daily, new_monthly}
