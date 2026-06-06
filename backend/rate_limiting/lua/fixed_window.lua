-- Fixed Window Rate Limiter
-- KEYS[1] = rate_limit:fw:{route_id}:{client_id}:{window_number}
-- ARGV[1] = max_requests
-- ARGV[2] = window_seconds
local key = KEYS[1]
local max_requests = tonumber(ARGV[1])
local window_seconds = tonumber(ARGV[2])

local current = redis.call('INCR', key)
if current == 1 then
    redis.call('EXPIRE', key, window_seconds)
end

if current > max_requests then
    return {0, max_requests - current}
end
return {1, max_requests - current}
