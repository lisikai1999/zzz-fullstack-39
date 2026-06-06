-- Atomic concurrency release.
-- Removes the token from both global and tenant sorted sets.
--
-- KEYS[1] = concurrency sorted set key (e.g. "gateway:connections")
-- KEYS[2] = per-tenant concurrency sorted set key (e.g. "gateway:tenant_conn:{tid}")
-- ARGV[1] = unique request token
--
-- Returns: {remaining_global_count, remaining_tenant_count}
local global_key = KEYS[1]
local tenant_key = KEYS[2]
local token = ARGV[1]

redis.call('ZREM', global_key, token)
redis.call('ZREM', tenant_key, token)

local global_count = redis.call('ZCARD', global_key)
local tenant_count = redis.call('ZCARD', tenant_key)

return {global_count, tenant_count}
