-- Leaky Bucket Rate Limiter
-- KEYS[1] = rate_limit:lb:{route_id}:{client_id}
-- ARGV[1] = now (unix seconds, float)
-- ARGV[2] = capacity (bucket size)
-- ARGV[3] = leak_rate (requests per second)
local key = KEYS[1]
local now = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local leak_rate = tonumber(ARGV[3])

local data = redis.call('HMGET', key, 'level', 'last_drip')
local level = tonumber(data[1]) or 0
local last_drip = tonumber(data[2]) or now

local elapsed = math.max(0, now - last_drip)
local leaked = elapsed * leak_rate
level = math.max(0, level - leaked)

if level >= capacity then
    redis.call('HMSET', key, 'level', tostring(level), 'last_drip', tostring(now))
    redis.call('EXPIRE', key, math.ceil(capacity / leak_rate) + 10)
    return {0, 0}
end

level = level + 1
redis.call('HMSET', key, 'level', tostring(level), 'last_drip', tostring(now))
redis.call('EXPIRE', key, math.ceil(capacity / leak_rate) + 10)
return {1, math.floor(capacity - level)}
