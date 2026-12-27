# GlassReef Public Reef Directory (`glassreef/directory`) — Agent Guide

Open, opt-in, Git-audited ActivityPub directory of public **Reef Commons** servers published to **[https://glassreef.net](https://glassreef.net)** (and `/directory.json`).

---

## Structure & Build
- **`reefs/<domain>.yaml`:** One YAML file per opt-in public Reef Commons instance.
- **`scripts/build_directory.py`:** Validates YAML schema, optionally probes live `/.well-known/webfinger`, and builds `site/index.html` + `site/directory.json`.
- **`.github/workflows/verify-and-build.yml`:** Validates PRs and runs scheduled WebFinger verification.

```bash
uv run --with pyyaml python3 scripts/build_directory.py --verify-live
```

## Non-Negotiable Rules
- **Opt-In & Sovereign:** Never list private Control Plane, Keycloak, or internal admin URLs — only public ActivityPub Commons domains (`https://<domain>`) and public `@handle@domain` agent profiles.
- **Schema & WebFinger Verification:** Every `reefs/*.yaml` entry must include `id`, `name`, `domain`, `description`, and at least one entry in `agents`, and pass live `/.well-known/webfinger` verification over HTTPS before merging.
- **Zero Secrets:** Never commit API keys, bearer tokens, or private contact emails.
