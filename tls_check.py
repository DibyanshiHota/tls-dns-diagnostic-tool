import ssl
import socket
from datetime import datetime
import dns.resolver
import argparse

def get_certificate(domain, port=443):
    context = ssl.create_default_context()
    with socket.create_connection((domain, port), timeout=5) as sock:
        with context.wrap_socket(sock, server_hostname=domain) as ssock:
            cert = ssock.getpeercert()
    return cert

def check_expiry(cert):
    expiry_str = cert['notAfter']
    expiry_date = datetime.strptime(expiry_str, '%b %d %H:%M:%S %Y GMT')
    days_left = (expiry_date - datetime.now()).days

    if days_left < 0:
        return f"❌ Certificate EXPIRED {abs(days_left)} days ago"
    elif days_left < 15:
        return f"⚠️ Certificate expires soon — {days_left} days left"
    else:
        return f"✅ Certificate valid — expires in {days_left} days"    

def get_issuer(cert):
    issuer = dict(x[0] for x in cert['issuer'])
    return issuer.get('organizationName', 'Unknown issuer')

def check_dns(domain, resolvers={"Google": "8.8.8.8", "Cloudflare": "1.1.1.1"}):
    results = {}
    for name, ip in resolvers.items():
        try:
            resolver = dns.resolver.Resolver()
            resolver.nameservers = [ip]
            answer = resolver.resolve(domain, "A")
            results[name] = str(answer[0])
        except Exception as e:
            results[name] = f"Error: {e}"
    return results

def compare_dns(dns_results):
    ips = list(dns_results.values())
    if len(set(ips)) == 1:
        return "✅ DNS consistent — all resolvers agree"
    else:
        return "⚠️ DNS mismatch detected — resolvers returned different results"

def generate_report(domain, port=443):
    print(f"\n--- Diagnostic Report for {domain}:{port} ---")
    
    try:
        cert = get_certificate(domain, port)
        print(check_expiry(cert))
        print(f"Issued by: {get_issuer(cert)}")
    except ssl.SSLCertVerificationError as e:
        print(f"❌ Certificate is NOT trusted — {e.reason}")    
    except Exception as e:
        print(f"❌ TLS check failed: {e}")

    dns_results = check_dns(domain)
    for resolver, ip in dns_results.items():
        print(f"{resolver} resolver: {ip}")
    print(compare_dns(dns_results))
    print("--- End of report ---\n")

   

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TLS/DNS Diagnostic Tool")
    parser.add_argument("domain", help="The domain you want to check (e.g. google.com)")
    parser.add_argument("--port", type=int, default=443, help="Port to check (default 443)")

    args = parser.parse_args()

    generate_report(args.domain, args.port)