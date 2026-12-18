# Branches

- `main`: primary product branch.
- `develop`: integration branch for work intended for `main`.
- `website`: static site and domain configuration only.

Feature work should branch from `develop`, be reviewed, and merge into `develop`. Promoted, stable changes move to `main`. The website is intentionally isolated to prevent product changes from affecting static-site deployment.

