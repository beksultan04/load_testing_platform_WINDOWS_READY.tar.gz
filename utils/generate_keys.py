#!/usr/bin/env python3
"""
Утилита для генерации ключей шифрования и секретных токенов
"""

import secrets
from cryptography.fernet import Fernet


def generate_secret_key():
    """Генерация SECRET_KEY для FastAPI"""
    return secrets.token_urlsafe(32)


def generate_encryption_key():
    """Генерация ключа шифрования для данных карт"""
    return Fernet.generate_key().decode()


def main():
    print("=" * 60)
    print("Генератор ключей для Load Testing Platform")
    print("=" * 60)
    print()
    
    print("1. SECRET_KEY для FastAPI:")
    print(f"   {generate_secret_key()}")
    print()
    
    print("2. CARD_DATA_ENCRYPTION_KEY для шифрования данных карт:")
    print(f"   {generate_encryption_key()}")
    print()
    
    print("=" * 60)
    print("Добавьте эти ключи в ваш .env файл")
    print("=" * 60)


if __name__ == "__main__":
    main()
