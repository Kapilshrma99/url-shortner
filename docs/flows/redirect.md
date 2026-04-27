# Redirect Flow

This is the hottest path in the entire system.

## Step By Step

1. Browser requests `GET /{short_code}`
2. Gateway routes request to `redirect-service`
3. Service checks Redis positive cache
4. If not found, service checks Redis negative cache
5. If still not found, service queries PostgreSQL
6. If URL exists, service stores it in Redis
7. Service verifies:
   - URL is active
   - URL is not flagged
   - URL is not expired
8. Service returns `301` or `302`
9. Service queues click analytics in the background
10. Analytics service later consumes and persists the event

## Why This Flow Is Fast

- cache-first lookup
- no synchronous analytics DB write
- no unnecessary joins
- small cached payload

## Failure Modes

### Redis Down

The service falls back to PostgreSQL.

### Kafka Slow Or Unavailable

Redirect can still succeed because analytics is not on the critical path.
