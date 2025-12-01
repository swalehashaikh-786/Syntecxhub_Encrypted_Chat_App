import socket
import threading
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# ================= AES CONFIG =================
# 32-byte AES-256 key (DEMO PURPOSES ONLY - in real life, don't hardcode keys)
KEY = b"0123456789abcdef0123456789abcdef"  # 32 bytes
BLOCK_SIZE = 16  # AES block size

def decrypt_message(data: bytes) -> str:
    """
    Data format: IV (16 bytes) + ciphertext
    """
    iv = data[:16]
    ciphertext = data[16:]
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ciphertext), BLOCK_SIZE)
    return plaintext.decode("utf-8", errors="ignore")

def encrypt_message(message: str) -> bytes:
    """
    Returns: IV (16 bytes) + ciphertext
    """
    iv = os.urandom(16)
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), BLOCK_SIZE))
    return iv + ciphertext

# ================= SERVER CONFIG =================
HOST = "0.0.0.0"  # listen on all interfaces
PORT = 5050

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []  # list of connected client sockets

print(f"[SERVER] Running on {HOST}:{PORT}")

def broadcast(sender, encrypted_msg: bytes):
    """
    Send encrypted message to all clients except sender.
    """
    for client in list(clients):
        if client is not sender:
            try:
                client.send(encrypted_msg)
            except Exception:
                # remove broken clients
                if client in clients:
                    clients.remove(client)
                client.close()

def handle_client(client: socket.socket, addr):
    """
    Handle a single client connection.
    """
    print(f"[NEW CONNECTION] {addr}")
    while True:
        try:
            data = client.recv(4096)
            if not data:
                print(f"[DISCONNECTED] {addr}")
                break

            # decrypt incoming message
            message = decrypt_message(data)
            print(f"[RECEIVED from {addr}] {message}")

            # log decrypted message to file
            with open("chat_log.txt", "a", encoding="utf-8") as f:
                f.write(f"{addr}: {message}\n")

            # broadcast same message (re-encrypted) to others
            encrypted_broadcast = encrypt_message(message)
            broadcast(client, encrypted_broadcast)

        except Exception as e:
            print(f"[ERROR with {addr}] {e}")
            break

    if client in clients:
        clients.remove(client)
    client.close()

def start_server():
    """
    Accept clients in a loop.
    """
    print("[SERVER] Waiting for connections...")
    while True:
        client, addr = server.accept()
        clients.append(client)
        thread = threading.Thread(target=handle_client, args=(client, addr), daemon=True)
        thread.start()

if __name__ == "__main__":
    start_server()
