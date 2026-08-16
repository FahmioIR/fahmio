# M3.5.1 — Free Public Alpha Deployment Enablement

M3.5.1 enables the released M3.5 synthetic-only product slice to run on exact
public HTTPS origins without weakening the local development CORS default.

## Runtime contract

- default CORS remains loopback-only
- public origins are opt-in through `ALT_PUBLIC_WEB_ORIGINS`
- only exact HTTPS origins without credentials, paths, query strings, or fragments are accepted
- malformed/unsafe origin configuration fails closed without echoing the supplied value
- practice persistence remains MEMORY for this public alpha
- production eligibility remains false
- high-stakes eligibility remains false
- genuine teacher-review Issue #23 remains authoritative and open

## Free public alpha target

The deployment orchestration creates two Render Free Web Services:

- `fahmio-alpha-web-amirmotefaker`
- `fahmio-alpha-api-amirmotefaker`

Both are pinned to the exact M3.5.1 merge SHA after GitHub merge.

This is a public synthetic alpha / product preview, not a production learner deployment.
Free Render services can cold-start after inactivity.
