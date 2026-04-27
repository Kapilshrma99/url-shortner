# Analytics Flow

This flow explains how click tracking moves through the system.

## Step By Step

1. Redirect-service resolves a short URL
2. Redirect-service creates an analytics payload
3. Payload is published to Kafka
4. Analytics-service consumer reads the event
5. Event is inserted into `url_analytics_events`
6. `urls.click_count` is incremented
7. Dashboard requests analytics APIs
8. Analytics-service reads PostgreSQL and returns aggregated results

## Why Kafka Is Useful Here

- isolates redirect latency from analytics writes
- allows retryable processing
- makes future enrichment easier

## Tradeoff

Analytics is eventually consistent, not perfectly immediate.

That is the right tradeoff for a redirect-heavy system.
