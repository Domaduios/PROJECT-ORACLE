# Security Policy

## Reporting a Vulnerability
Please do not open public GitHub issues for suspected security vulnerabilities. Report vulnerabilities privately to the repository maintainer with reproduction steps and impact details.

## Security Architecture
- **Authentication & Authorization:** JWT bearer tokens (`HS256`) with `bcrypt` password hashing and per-user project ownership checks (`get_owned_project`) on every project-scoped endpoint.
- **Database Isolation:** Supabase PostgreSQL with Row Level Security (`ENABLE ROW LEVEL SECURITY`) enabled on all `public` tables and a least-privilege application role (`oracle_app`), blocking anonymous/direct PostgREST Data API access.
- **GitHub Import & SSRF Protection:** Only `https://` URLs on an allowlist (`github.com`, `gitlab.com`, `bitbucket.org`, `codeberg.org`) are accepted; DNS resolution rejects private/loopback/link-local/reserved IPs; shallow clones disable hooks and terminal credential prompts.
- **GitHub Webhook Verification:** Incoming webhooks verify `X-Hub-Signature-256` via HMAC-SHA256 (`hmac.compare_digest`) and deduplicate delivery IDs (`X-GitHub-Delivery`).
- **Approval-Gated Docker Sandbox:** Repository tests never run automatically on import or sync. Execution requires explicit user approval and runs inside isolated Docker containers (`--network=none`, `--read-only`, `--cap-drop=ALL`, CPU/memory/PID limits, and timeouts) with no host fallback.
- **Secret Handling:** `.env` files, database credentials, API keys, and webhook secrets are read strictly server-side and never returned to the frontend or committed to version control.
