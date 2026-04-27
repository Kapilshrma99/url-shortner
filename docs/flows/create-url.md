# Create URL Flow

This flow starts when a logged-in user creates a new short URL from the dashboard.

## Step By Step

1. User fills the form in the frontend
2. Frontend sends `POST /api/v1/urls`
3. Gateway routes request to `url-service`
4. URL service authenticates the JWT
5. URL service rate-limits the request
6. URL service validates and normalizes the original URL
7. URL service checks custom alias rules if supplied
8. URL row is inserted into PostgreSQL
9. Base62 short code is generated if needed
10. URL mapping is cached in Redis
11. API returns the created short URL to the frontend

## Important Concepts

### Validation Before Persistence

The system rejects bad input early so the database stays cleaner.

### Cache Warm-Up

The created URL is cached immediately, so the first redirect can be fast.
