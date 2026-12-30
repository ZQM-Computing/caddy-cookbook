# Installation and runtime prerequisites

## Current offline pattern

The bundled Caddyfile fixture is parsed using the Python standard library. It does not require Caddy, Docker, a backend service, DNS, a domain, or network access.

```bash
python examples/pattern.py
python -m unittest discover -s tests -v
```

## Optional Caddy reverse proxy

Live proxy/HTTPS patterns require Caddy and a backend service. Automatic public certificate issuance additionally requires a domain you control, correct DNS, reachable challenge ports, and authorization to expose the service.

Use the official [Caddy installation documentation](https://caddyserver.com/docs/install) for the target OS or container runtime. Verify:

```bash
caddy version
caddy validate --config /path/to/Caddyfile
```

The config path is a placeholder; validate only a reviewed local configuration. Keep test backends and admin endpoints private. Do not change public DNS, firewall rules, or production proxy configuration as part of cookbook installation.

**Status: offline fixture runnable; live Caddy proxy and certificate workflow not implemented or validated.**
