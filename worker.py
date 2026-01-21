#!/usr/bin/env python3
import socket
import argparse
import json
import time
import crypt

BUFFER_SIZE = 4096

def recv_msg(sock):
    length = int.from_bytes(sock.recv(4), "big")
    data = b""
    while len(data) < length:
        data += sock.recv(BUFFER_SIZE)
    return json.loads(data.decode())

def send_msg(sock, obj):
    data = json.dumps(obj).encode()
    sock.sendall(len(data).to_bytes(4, "big") + data)

def crack_password(full_hash, charset, length):
    start = time.perf_counter()
    for a in charset:
        for b in charset:
            for c in charset:
                candidate = a + b + c
                if crypt.crypt(candidate, full_hash) == full_hash:
                    return True, candidate, time.perf_counter() - start
    return False, None, time.perf_counter() - start

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", required=True)
    parser.add_argument("-p", type=int, required=True)
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((args.c, args.p))

    # Register
    send_msg(sock, {"type": "REGISTER"})

    # Receive job
    job = recv_msg(sock)

    found, password, compute_time = crack_password(
        job["hash"],
        job["charset"],
        job["length"]
    )

    # Send result
    send_msg(sock, {
        "type": "RESULT",
        "found": found,
        "password": password,
        "compute_time": compute_time
    })

    sock.close()

if __name__ == "__main__":
    main()
