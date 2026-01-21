#!/usr/bin/env python3
import socket
import argparse
import json
import time
import crypt

BUFFER_SIZE = 4096

def recv_msg(conn):
    length = int.from_bytes(conn.recv(4), "big")
    data = b""
    while len(data) < length:
        data += conn.recv(BUFFER_SIZE)
    return json.loads(data.decode())

def send_msg(conn, obj):
    data = json.dumps(obj).encode()
    conn.sendall(len(data).to_bytes(4, "big") + data)

def parse_shadow(shadow_file, username):
    with open(shadow_file, "r") as f:
        for line in f:
            if line.startswith(username + ":"):
                parts = line.strip().split(":")
                hash_field = parts[1]
                return hash_field
    raise ValueError("User not found in shadow file")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", required=True)
    parser.add_argument("-u", required=True)
    parser.add_argument("-p", type=int, required=True)
    args = parser.parse_args()

    t_start = time.perf_counter()

    # Parse shadow file
    t_parse_start = time.perf_counter()
    full_hash = parse_shadow(args.f, args.u)
    t_parse_end = time.perf_counter()

    # Start server
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("", args.p))
    server.listen(1)
    print("Controller listening...")

    conn, addr = server.accept()
    print(f"Worker connected from {addr}")

    # Registration
    recv_msg(conn)

    # Send job
    t_send_start = time.perf_counter()
    job = {
        "type": "JOB",
        "hash": full_hash,
        "length": 3,
        "charset": (
            "abcdefghijklmnopqrstuvwxyz"
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "0123456789"
            "!@#$%^&*()-_=+[]{}|;:',.<>/?"
        )
    }
    send_msg(conn, job)
    t_send_end = time.perf_counter()

    # Receive result
    result = recv_msg(conn)
    t_end = time.perf_counter()

    # Output
    print("\n=== RESULTS ===")
    print(f"Password found: {result['found']}")
    if result["found"]:
        print(f"Password: {result['password']}")

    print("\n=== TIMING (seconds) ===")
    print(f"Parse time:        {t_parse_end - t_parse_start:.6f}")
    print(f"Send latency:      {t_send_end - t_send_start:.6f}")
    print(f"Worker compute:    {result['compute_time']:.6f}")
    print(f"Return latency:    {t_end - t_send_end - result['compute_time']:.6f}")
    print(f"Total runtime:     {t_end - t_start:.6f}")

    conn.close()
    server.close()

if __name__ == "__main__":
    main()
