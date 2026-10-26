#!/usr/bin/env python3
"""Diagnóstico de conectividad Atlas sin credenciales ni operaciones de datos.

Verifica SRV DNS, TCP, TLS con certificado y nombre verificados de cada nodo.
No lee URI, contraseñas ni archivos de configuración; no cambia Atlas.
"""
from __future__ import annotations

import argparse
import platform
import socket
import ssl
import sys
from dataclasses import dataclass

DEFAULT_CLUSTER_HOST = "centauro-bridge-mvp.v27fcpn.mongodb.net"


@dataclass(frozen=True)
class Node:
    hostname: str
    port: int


def safe_error(exc: BaseException) -> str:
    """Solo clase y razón SSL predefinida; nunca volcar la excepción."""
    kind = type(exc).__name__
    if isinstance(exc, ssl.SSLError):
        reason = str(getattr(exc, "reason", "") or "UNKNOWN")
        # Razones SSL son identificadores simbólicos, no texto del proveedor.
        reason = "".join(c for c in reason if c.isupper() or c.isdigit() or c == "_")[:64]
        return f"{kind}:{reason or 'UNKNOWN'}"
    if isinstance(exc, socket.timeout) or isinstance(exc, TimeoutError):
        return f"{kind}:TIMEOUT"
    if isinstance(exc, OSError):
        return f"{kind}:OS_ERROR_{getattr(exc, 'errno', 'UNKNOWN')}"
    return kind


def get_nodes(srv_host: str) -> list[Node]:
    import dns.resolver

    answers = dns.resolver.resolve(f"_mongodb._tcp.{srv_host}", "SRV", lifetime=8.0)
    nodes = {Node(str(rr.target).rstrip("."), int(rr.port)) for rr in answers}
    if not nodes:
        raise RuntimeError("No SRV records")
    return sorted(nodes, key=lambda n: (n.hostname, n.port))


def probe(node: Node) -> tuple[str, str, str]:
    try:
        addresses = socket.getaddrinfo(node.hostname, node.port, type=socket.SOCK_STREAM)
        if not addresses:
            return "DNS_FAIL", "NOT_RUN", "NOT_RUN"
    except (OSError, socket.gaierror):
        return "DNS_FAIL", "NOT_RUN", "NOT_RUN"

    try:
        stream = socket.create_connection((node.hostname, node.port), timeout=6.0)
    except OSError as exc:
        return "DNS_OK", f"TCP_FAIL:{safe_error(exc)}", "NOT_RUN"

    with stream:
        try:
            context = ssl.create_default_context()
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            context.check_hostname = True
            context.verify_mode = ssl.CERT_REQUIRED
            with context.wrap_socket(stream, server_hostname=node.hostname) as tls:
                return "DNS_OK", "TCP_OK", f"TLS_OK:{tls.version()}"
        except (ssl.SSLError, OSError) as exc:
            return "DNS_OK", "TCP_OK", f"TLS_FAIL:{safe_error(exc)}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Centauro Bridge — prueba DNS/TCP/TLS no autenticada")
    parser.add_argument("--host", default=DEFAULT_CLUSTER_HOST, help="Solo hostname SRV sin usuario ni contraseña")
    parser.add_argument("--repeticiones", type=int, default=2, choices=(1, 2, 3))
    args = parser.parse_args()
    host = args.host.strip().lower().rstrip(".")
    if (not host or ":" in host or "/" in host or "@" in host or "?" in host or " " in host):
        print("ERROR: indicar SOLO el hostname DNS SRV, nunca una URI o credencial")
        return 2
    print(f"Sistema={platform.system()} Python={platform.python_version()} OpenSSL={ssl.OPENSSL_VERSION}")
    print("Sin claves. No modifica nada. No desactiva verificación TLS.")
    try:
        nodes = get_nodes(host)
    except Exception as exc:
        print("SRV_DNS_FAIL", safe_error(exc))
        return 1
    print(f"SRV_DNS_OK nodos={len(nodes)}")
    failures = 0
    for idx, node in enumerate(nodes, start=1):
        # Solo alias públicos en salida para poder compartirla sin los hosts.
        for attempt in range(1, args.repeticiones + 1):
            dns_status, tcp_status, tls_status = probe(node)
            print(f"nodo_{idx} intento_{attempt}: {dns_status} {tcp_status} {tls_status}")
            if not tls_status.startswith("TLS_OK:"):
                failures += 1
    print(f"RESUMEN: intentos={len(nodes)*args.repeticiones} fallos={failures}")
    print("Una prueba TLS correcta NO acredita contraseña, permisos ni escrituras de MongoDB.")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
