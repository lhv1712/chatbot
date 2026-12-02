"""TCP health checks."""
import socket

PORTS = {"evennia_game": 4000, "evennia_web": 4001, "ai": 8080}


def check(port, host="127.0.0.1", timeout=2):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        return s.connect_ex((host, port)) == 0
    finally:
        s.close()


def all_status():
    return {name: check(port) for name, port in PORTS.items()}