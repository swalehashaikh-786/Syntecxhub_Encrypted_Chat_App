# Syntecxhub_Encrypted_Chat_App

A secure multi-client chat application built using Python, Socket Programming, Threading, and AES-256 encryption.  
This project is submitted as **Week 2 Task** for the Syntecxhub Cyber Security Internship.

## Features
- AES-256 encrypted messaging (CBC mode with random IV per message)
- Multi-client support using threading
- Server-side message logging
- Simple client/server architecture

## Encryption Details
- Algorithm: AES-256
- Mode: CBC
- Padding: PKCS7
- IV: 16 bytes (random for each message)
- Key: Pre-shared key (hardcoded for demo)

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
