-- Sliding Window Counter Rate Limiter
-- KEYS[1] = rate_limit:swc:{route_id}:{client_id}:{prev_window}
-- KEYS[2] = rate_limit:swc:{route_id}:{client_id}:{curr_window}
-- ARGV[1] = now (unix seconds, float)
-- ARGV[2] = window_seconds
-- ARGV[3] = max_requests
local prev_key = KEYS[1]
local curr_key = KEYS[2]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local max_requests = tonumber(ARGV[3])

local current_window_start = math.floor(now / window) * window
local elapsed = now - current_window_start
local weight_prev = 1.0 - (elapsed / window)

local prev_count = tonumber(redis.call('GET', prev_key) or "0") or 0
local curr_count = tonumber(redis.call('GET', curr_key) or "0") or 0

local estimated = math.floor(prev_count * weight_prev) + curr_count

if estimated >= max_requests then
    return {0, 0}
end

local new_count = redis.call('INCR', curr_key)
if new_count == 1 then
    redis.call('EXPIRE', curr_key, window * 2)
end

return {1, max_requests - estimated - 1}
