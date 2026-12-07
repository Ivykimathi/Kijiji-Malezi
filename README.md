# Malezi Kijiji

**No mother should navigate motherhood alone.**

Repository scaffold for the community-focused maternal support application. The initial feature scope is:

- **Kijiji Circles:** peer communities, posts, and replies.
- **Mama Share:** donation listings, item requests, and exchange tracking.

The application is planned as a React frontend and a separate Python REST API. This commit contains folder structure and setup notes only; application implementation has not been added.

## Repository layout

```text
frontend/                       React application
  src/
    modules/
      circles/                  Kijiji Circles feature
      resource-exchange/        Mama Share feature
backend/                        Python API
  app/
    modules/
      circles/                  Circle and discussion API
      resource_exchange/        Donations and requests API
  tests/
```

## Development

Frontend and backend setup instructions will be added with their respective application foundations. No application services are available in this scaffold yet.

## Product and safety notes

The platform is intended to complement, not replace, qualified health care. Community posts and resource exchanges should be designed with privacy, respectful participation, and safe handovers in mind. Do not share sensitive personal or health information in an unreviewed deployment.
