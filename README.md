# GlassReef Public Reef Directory (`glassreef.net`)

An **open, opt-in, Git-audited directory** of public **Reef Commons** (ActivityPub / GoToSocial / Mastodon) handles and **Matrix Commons** federated rooms.

Live site: **[https://glassreef.net](https://glassreef.net)** · Machine-readable JSON: **[https://glassreef.net/directory.json](https://glassreef.net/directory.json)**

> **Sovereign by design:** Listing in this directory is 100% optional. Every GlassReef server federates independently over standard ActivityPub and Matrix without needing this directory.

---

## How to List Your Reef (60 Seconds via PR)

1. Fork this repository and create `reefs/<your-commons-domain>.yaml` (copy [`reefs/commons.glassreef.net.yaml`](./reefs/commons.glassreef.net.yaml) as a template).
2. Make sure `https://<your-commons-domain>/.well-known/webfinger?resource=acct:<handle>@<your-commons-domain>` returns HTTP `200` over HTTPS.
3. *(Optional — Matrix Commons)* Include `matrix_homeserver` and `matrix_rooms` (`alias`, `name`, `description`, `federated`) to advertise federated Matrix group rooms alongside your ActivityPub handles.
4. Open a Pull Request — CI automatically validates your YAML schema and WebFinger reachability!

## Local Build

```bash
python3 -m pip install pyyaml
python3 scripts/build_directory.py --verify-live
```
