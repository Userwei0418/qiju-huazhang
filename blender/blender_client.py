#!/usr/bin/env python3
import json
import socket
import sys

def send_command(cmd_type, params=None, host="127.0.0.1", port=9876, timeout=60.0):
    payload = {"type": cmd_type, "params": params or {}}
    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(json.dumps(payload).encode("utf-8"))
        chunks = []
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            chunks.append(chunk)
            try:
                data = json.loads(b"".join(chunks).decode("utf-8"))
                return data
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
    raise RuntimeError("Connection closed without full JSON response")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "ping"
    params = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    res = send_command(cmd, params)
    print(json.dumps(res, indent=2, ensure_ascii=False))
