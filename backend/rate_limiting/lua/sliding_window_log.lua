-- Sliding Window Log Rate Limiter
-- KEYS[1] = rate_limit:swl:{route_id}:{client_id}
-- ARGV[1] = now (unix ms)
-- ARGV[2] = window_seconds
-- ARGV[3] = max_requests
-- ARGV[4] = unique request id
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window_ms = tonumber(ARGV[2]) * 1000
local max_requests = tonumber(ARGV[3])
local request_id = ARGV[4]

local window_start = now - window_ms
redis.call('ZREMRANGEBYSCORE', key, '-inf', window_start)

local count = redis.call('ZCARD', key)

if count >= max_requests then
    return {0, 0}
end

redis.call('ZADD', key, now, request_id)
redis.call('PEXPIRE', key, window_ms + 1000)

return {1, max_requests - count - 1}
