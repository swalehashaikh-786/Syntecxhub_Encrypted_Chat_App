import socket
import threading
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# ================= AES CONFIG =================
# Must be SAME as server
KEY = b"0123456789abcdef0123456789abcdef"  # 32 bytes
BLOCK_SIZE = 16

def decrypt_message(data: bytes) -> str:
    iv = data[:16]
    ciphertext = data[16:]
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ciphertext), BLOCK_SIZE)
    return plaintext.decode("utf-8", errors="ignore")

def encrypt_message(message: str) -> bytes:
    iv = os.urandom(16)
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), BLOCK_SIZE))
    return iv + ciphertext

# ================= CLIENT CONFIG =================
HOST = "127.0.0.1"  # change to server IP if needed
PORT = 5050

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

print(f"[CLIENT] Connected to {HOST}:{PORT}")

def receive_messages():
    while True:
        try:
            data = client.recv(4096)
            if data:
                message = decrypt_message(data)
                print(f"\n< {message}")
                print("> ", end="", flush=True)
        except Exception as e:
            print(f"\n[ERROR receiving] {e}")
            client.close()
            break

def send_messages():
    while True:
        msg = input("> ")
        if not msg.strip():
            continue
        encrypted = encrypt_message(msg)
        try:
            client.send(encrypted)
        except Exception as e:
            print(f"[ERROR sending] {e}")
            client.close()
            break

if __name__ == "__main__":
    # Start receiver thread
    recv_thread = threading.Thread(target=receive_messages, daemon=True)
    recv_thread.start()

    # Handle sending in main thread
    send_messages()
