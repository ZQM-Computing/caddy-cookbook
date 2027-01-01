# Reverse proxy and TLS operations

This page covers running Caddy as a reverse proxy in front of a backend
service, with automatic HTTPS where a public domain is involved. It
complements the offline Caddyfile-parsing pattern in this repository, which
uses a bundled fixture and the Python standard library. A live Caddy proxy,
certificate issuance, and backend integration are not validated by this
repository. Prove each step against the Caddy version you deploy, in an
environment you control, before exposing any service.

## What Caddy is doing for you

Caddy is a web server whose configuration, most often a Caddyfile, declares
site addresses and directives. A site block for a hostname with a
`reverse_proxy` directive forwards requests to a backend and returns its
responses. When the site address is a public domain name and Caddy can prove
control of it, Caddy obtains and renews a TLS certificate automatically
through ACME, redirects plain HTTP to HTTPS, and serves HTTP/2 and HTTP/3
where supported. That automation removes manual certificate handling, but it
does not remove the need to understand DNS, ports, and what the backend
trusts.

A minimal shape looks like this, with a reserved example domain:

```caddyfile
app.example.invalid {
    reverse_proxy 127.0.0.1:8080
}
```

The backend here listens only on the loopback interface, so the only way in
from the network is through Caddy. That is the right default: if the backend
also listens on a public interface, clients can bypass the proxy, its TLS,
and any access controls it enforces.

## Configuration workflow

Treat the Caddyfile as code. Keep it in version control, review changes, and
validate before reloading:

```bash
caddy validate --config /path/to/Caddyfile
caddy fmt --overwrite /path/to/Caddyfile
```

`caddy validate` parses the configuration and reports errors without serving
traffic. `caddy fmt` normalizes formatting so diffs stay readable. Reloading
a running instance should use the documented reload path for your deployment
rather than a hard restart, so existing connections are not dropped
unnecessarily. Keep one site block per service where practical; a single
large block mixing unrelated hosts, redirects, and header rules becomes hard
to review and easy to break with a small edit.

Decide explicitly which headers the backend receives. Caddy's reverse proxy
passes forwarding headers such as `X-Forwarded-For` and `X-Forwarded-Proto`
by default in current versions, and many frameworks need to be told to trust
them before they will generate correct absolute URLs or log real client
addresses. Trusting forwarded headers is only safe when the backend cannot
be reached except through the proxy; otherwise a direct client can spoof
them. The same reasoning applies to any identity header an authentication
layer in front of Caddy might set.

## TLS and DNS failure modes

Automatic HTTPS fails in predictable ways. DNS for the hostname must resolve
to the host running Caddy, and the HTTP or TLS-ALPN challenge ports must be
reachable from the internet for the usual ACME challenges; a firewall, a
carrier-grade NAT address, or another process already bound to the port will
block issuance. Rate limits at the certificate authority punish repeated
failed attempts and repeated re-issuance, so test with a staging or internal
configuration first, and persist Caddy's data directory across restarts.
Losing that storage means re-issuing certificates, and doing it often enough
can exhaust issuance limits for the domain.

For internal-only names, public certificates are not available. Options
include Caddy's internal certificate authority, a private ACME server, or
plain HTTP on a trusted network with the risk understood and documented.
Whichever is chosen, write down how clients are expected to trust the
certificate; a service that trains users to click through browser warnings is
worse than one with an explicit internal trust setup.

Watch expiry and renewal as an operational signal even though renewal is
automatic. Renewal can fail silently if DNS changes, ports close, or storage
becomes read-only. Alert on certificate expiry approaching and on repeated
ACME errors in the log, rather than discovering the problem from users.

## Proxy behavior worth checking

Verify, with requests rather than assumptions, how the deployed configuration
handles: large request and response bodies, long-lived connections such as
websockets or server-sent events, request timeouts for slow backends, and
what a client receives when the backend is down. A proxy that returns a
generic error page is fine; a proxy that hangs until the client times out
makes incidents hard to diagnose. Health checks, where configured, should hit
a cheap backend endpoint that reflects real readiness, and their interval and
failure thresholds should match how quickly you want traffic withdrawn.

Compression, caching headers, and security headers belong in the reviewed
configuration, not in ad hoc edits on the host. If Caddy adds headers such as
`Strict-Transport-Security`, confirm the backend is not also setting
conflicting values. Test redirects carefully: an HTTP-to-HTTPS redirect is
desirable for browsers but can break a non-browser client that posts to the
HTTP address and does not follow redirects with the body intact.

## Security and operations notes

Caddy exposes an admin endpoint for configuration management. Keep it bound
to loopback or otherwise restricted, and never expose it to untrusted
networks: anyone who can reach it can reconfigure the server. Run Caddy as an
unprivileged user with only the capabilities needed to bind its ports, keep
the binary and any modules updated, and prefer a stock build unless a plugin
is genuinely required, because every plugin is additional code in the request
path. Log access and errors to a place that is rotated and reviewed; proxy
logs are often the first evidence in an incident and may contain sensitive
paths or query strings, so handle retention accordingly. Finally, document
each site's backend, owner, and reason for existing. A reverse proxy tends to
accumulate forgotten routes to forgotten services, and an unowned route is
both a security exposure and a future outage waiting for a cleanup.
