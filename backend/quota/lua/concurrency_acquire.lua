-- Atomic concurrency acquire with TTL self-cleanup.
-- Uses a sorted set where score = expiry timestamp.
-- Each request registers a unique token. Expired entries are pruned on every call.
--
-- KEYS[1] = concurrency sorted set key (e.g. "gateway:connections")
-- KEYS[2] = per-tenant concurrency sorted set key (e.g. "gateway:tenant_conn:{tid}")
-- ARGV[1] = unique request token
-- ARGV[2] = current time (unix seconds, float)
-- ARGV[3] = ttl seconds (max request lifetime before auto-expire)
--
-- Returns: {current_global_count, current_tenant_count}
local global_key = KEYS[1]
local tenant_key = KEYS[2]
local token = ARGV[1]
local now = tonumber(ARGV[2])
local ttl = tonumber(ARGV[3])
local expiry = now + ttl

-- Prune expired entries from both sets
redis.call('ZREMRANGEBYSCORE', global_key, '-inf', now)
redis.call('ZREMRANGEBYSCORE', tenant_key, '-inf', now)

-- Register this request
redis.call('ZADD', global_key, expiry, token)
redis.call('ZADD', tenant_key, expiry, token)

-- Set key expiry as safety net
redis.call('EXPIRE', global_key, ttl + 10)
redis.call('EXPIRE', tenant_key, ttl + 10)

local global_count = redis.call('ZCARD', global_key)
local tenant_count = redis.call('ZCARD', tenant_key)

return {global_count, tenant_count}
