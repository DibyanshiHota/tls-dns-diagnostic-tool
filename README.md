# TLS/DNS Diagnostic Tool

A CLI tool that diagnoses TLS certificate and DNS resolution issues, translating raw handshake/resolution data into a plain-English root-cause report.

## What it does

- Checks a domain's TLS certificate: expiry date, issuer, and trust validity
- Cross-checks DNS resolution across multiple public resolvers (Google, Cloudflare) to detect mismatches or propagation issues
- Outputs a clear, plain-English diagnostic report instead of raw errors or stack traces

## Why I built this

Most "why won't this connection work" support tickets trace back to either an expired/untrusted certificate or a DNS issue. This tool automates the first-pass diagnosis a support technician would normally do manually — pointing directly at the likely root cause instead of raw technical output.

## Usage

```
pip install -r requirements.txt
python tls_check.py <domain> [--port PORT]
```

Example:
```
python tls_check.py google.com
```

## Example Output

**Healthy domain:**

```
python tls_check.py google.com
```

![Successful diagnostic report for google.com](screenshots/success_google.png)

*Note: the DNS "mismatch" above is expected for large multi-server domains like Google — see Notes section below.*

## Failure Case Testing

To validate the tool actually detects broken certificates — not just healthy ones — I generated a self-signed certificate with OpenSSL, served it via a local Python HTTPS server, and pointed the tool at it:

```
python tls_check.py localhost --port 4443
```

![Diagnostic report correctly flagging a self-signed, untrusted certificate](screenshots/failure_selfsigned.png)

This confirms the tool correctly flags an untrusted certificate rather than silently passing it.

## CLI Help

```
python tls_check.py --help
```

![CLI help output showing usage and options](screenshots/help_output.png)

## Notes

- A DNS mismatch does not always indicate a problem. Large services (e.g. Google) intentionally return different IPs to different resolvers for load balancing/CDN purposes. A mismatch is a signal worth investigating further, not proof of a misconfiguration.
- This is a rule-based diagnostic tool built for learning and demonstration purposes, not a production-grade security scanner.

## Tech Stack

Python, `ssl`, `socket`, `dnspython`, `argparse`, OpenSSL (for failure-case testing)