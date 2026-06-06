-- Token Bucket Rate Limiter
-- KEYS[1] = rate_limit:tb:{route_id}:{client_id}
-- ARGV[1] = now (unix seconds, float)
-- ARGV[2] = capacity (max tokens)
-- ARGV[3] = refill_rate (tokens per second)
local key = KEYS[1]
local now = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local refill_rate = tonumber(ARGV[3])

local data = redis.call('HMGET', key, 'tokens', 'last_refill')
local tokens = tonumber(data[1])
local last_refill = tonumber(data[2])

if tokens == nil then
    tokens = capacity
    last_refill = now
end

local elapsed = math.max(0, now - last_refill)
local refilled = elapsed * refill_rate
tokens = math.min(capacity, tokens + refilled)

if tokens < 1 then
    redis.call('HMSET', key, 'tokens', tostring(tokens), 'last_refill', tostring(now))
    redis.call('EXPIRE', key, math.ceil(capacity / refill_rate) + 10)
    return {0, 0}
end

tokens = tokens - 1
redis.call('HMSET', key, 'tokens', tostring(tokens), 'last_refill', tostring(now))
redis.call('EXPIRE', key, math.ceil(capacity / refill_rate) + 10)
return {1, math.floor(tokens)}
