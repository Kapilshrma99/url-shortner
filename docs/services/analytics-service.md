# Analytics Service

The analytics service is responsible for asynchronous click processing and reporting.

## Main Files

- `backend/analytics_service/app/main.py`
- `backend/analytics_service/app/services/consumer.py`
- `backend/analytics_service/app/dependencies/auth.py`

## Responsibilities

- consume click events from Kafka
- store analytics events in PostgreSQL
- increment `click_count`
- serve analytics APIs for the authenticated user

## Why Analytics Is Asynchronous

Redirect speed matters more than immediate analytics consistency.

By using Kafka:

- redirect requests finish faster
- analytics writes are decoupled
- failures can be retried more safely

## Consumer Flow

1. service starts Kafka consumer
2. consumer listens to the click topic
3. each message is decoded
4. analytics row is inserted
5. `urls.click_count` is incremented
6. transaction is committed

## Analytics API Endpoints

- `GET /api/v1/analytics/summary`
- `GET /api/v1/analytics/{short_code}`

## Data Returned

### Summary

- total clicks for current user
- top links by click volume

### Per-Link

- total clicks
- top countries
- top devices
- top referrers

## Authorization Model

Analytics endpoints validate JWTs and then restrict results to URLs owned by the authenticated user.

This matters because analytics is sensitive business data.

## Future Improvements

Good next steps include:

- hourly rollup tables
- partitioned analytics events
- dead-letter topic for broken events
- geo enrichment from IP database
- bot scoring pipeline
