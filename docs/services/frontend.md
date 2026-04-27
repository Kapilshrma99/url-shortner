# Frontend

The frontend is a React dashboard that interacts with the backend through the gateway.

## Main Files

- `frontend/src/pages/App.jsx`
- `frontend/src/components/AuthPanel.jsx`
- `frontend/src/components/LinkForm.jsx`
- `frontend/src/components/LinkTable.jsx`
- `frontend/src/components/AnalyticsChart.jsx`
- `frontend/src/components/AnalyticsDetail.jsx`
- `frontend/src/services/api.js`
- `frontend/src/services/auth.js`

## User Features

- register and login
- create short links
- view all owned links
- view top-link chart
- view per-link analytics
- sign out

## How API Calls Work

The frontend uses a shared Axios instance.

Important behavior:

- base URL comes from `VITE_API_BASE_URL`
- JWT token is attached automatically if available
- `401` responses clear local session state

## Session Handling

The browser stores:

- token
- user profile

This is currently handled in local storage for simplicity.

## Main Screen Structure

The main dashboard page combines:

- hero summary
- create form
- analytics chart
- URL table
- per-link detail panel

## How To Extend Safely

Useful next additions:

- dedicated route pages instead of a single page app shell
- link detail page with timeseries charts
- refresh tokens
- toast notifications
- filters and pagination

## Important Teaching Point

The frontend is intentionally thin.

Business rules should stay in the backend. The frontend should mostly:

- collect user input
- call APIs
- display results
