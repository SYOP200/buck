# Architecture

buck is a small orchestration foundation:

1. A Go CLI/TUI presents status and local controls.
2. Python package code provides pip-distributed client and tool primitives.
3. Node.js, Go, or PHP backends expose an adapter/health surface.
4. The selected backend forwards requests to a configured local or remote model API.
5. Antlers (plugins and tools) are opt-in and should declare permissions.

## Deployment boundary

Keep credentials and model endpoints in server environment variables. Do not bundle secrets.
Before exposing a deployment publicly, add authentication, rate limiting, request limits,
audit logging, and HTTPS. Public render/Vercel/VM deployments should not receive unrestricted
host shell or filesystem access.

