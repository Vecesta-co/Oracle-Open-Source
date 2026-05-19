# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Ed25519 cryptographic signing for ORACLE-OS."""

import base64
import json
import os
from pathlib import Path
from typing import Any, Dict, Tuple, Union, Optional

import nacl.signing
import nacl.encoding
import nacl.exceptions
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from oracle.config import config


class OracleSigner:
    """Handles Ed25519 key generation, signing, and verification.
    
    Keys are stored encrypted locally using a password-derived key.
    """

    def __init__(self, private_key_b64: Optional[str] = None):
        """Initialize the signer with an optional private key.
        
        If no key is provided, it attempts to load from the configured path.
        """
        self.signing_key = None
        if private_key_b64:
            self.signing_key = nacl.signing.SigningKey(
                private_key_b64, 
                encoder=nacl.encoding.Base64Encoder
            )

    @classmethod
    def generate_keypair(cls) -> Tuple[str, str]:
        """Generate a new Ed25519 keypair.
        
        Returns:
            Tuple[str, str]: (public_key_b64, private_key_b64)
        """
        signing_key = nacl.signing.SigningKey.generate()
        verify_key = signing_key.verify_key
        
        public_key_b64 = verify_key.encode(encoder=nacl.encoding.Base64Encoder).decode("utf-8")
        private_key_b64 = signing_key.encode(encoder=nacl.encoding.Base64Encoder).decode("utf-8")
        
        return public_key_b64, private_key_b64

    def sign(self, data: Union[bytes, str, Dict[str, Any]]) -> str:
        """Sign data using the Ed25519 private key.
        
        Args:
            data: The data to sign. Can be bytes, string, or a JSON-serializable dict.
            
        Returns:
            str: Base64-encoded signature.
        """
        if not self.signing_key:
            raise ValueError("Signer initialized without a private key.")
            
        if isinstance(data, dict):
            # Deterministic JSON serialization
            message = json.dumps(data, sort_keys=True).encode("utf-8")
        elif isinstance(data, str):
            message = data.encode("utf-8")
        else:
            message = data
            
        signed = self.signing_key.sign(message)
        return base64.b64encode(signed.signature).decode("utf-8")

    @staticmethod
    def verify(data: Union[bytes, str, Dict[str, Any]], 
               signature_b64: str, 
               public_key_b64: str) -> bool:
        """Verify an Ed25519 signature.
        
        Args:
            data: The data that was signed.
            signature_b64: The Base64-encoded signature.
            public_key_b64: The Base64-encoded public key.
            
        Returns:
            bool: True if valid, False otherwise.
        """
        try:
            verify_key = nacl.signing.VerifyKey(
                public_key_b64, 
                encoder=nacl.encoding.Base64Encoder
            )
            
            if isinstance(data, dict):
                message = json.dumps(data, sort_keys=True).encode("utf-8")
            elif isinstance(data, str):
                message = data.encode("utf-8")
            else:
                message = data
                
            signature = base64.b64decode(signature_b64)
            verify_key.verify(message, signature)
            return True
        except (nacl.exceptions.BadSignatureError, Exception):
            return False

    def save_key(self, password: str, path: Optional[Path] = None) -> None:
        """Encrypt and save the private key to disk.
        
        Uses Fernet (AES-128 in CBC mode) with PBKDF2 password derivation.
        """
        if not self.signing_key:
            raise ValueError("No signing key to save.")
            
        path = path or config.signing_key_path
        if not path:
            raise ValueError("No key path provided.")
            
        # Key derivation
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        f = Fernet(key)
        
        private_key_bytes = self.signing_key.encode(encoder=nacl.encoding.Base64Encoder)
        encrypted_key = f.encrypt(private_key_bytes)
        
        # Store salt + encrypted data
        with open(path, "wb") as key_file:
            key_file.write(salt + encrypted_key)

    @classmethod
    def load_key(cls, password: str, path: Optional[Path] = None) -> "OracleSigner":
        """Load and decrypt a private key from disk."""
        path = path or config.signing_key_path
        if not path or not path.exists():
            raise FileNotFoundError(f"Key file not found at {path}")
            
        with open(path, "rb") as key_file:
            data = key_file.read()
            
        salt = data[:16]
        encrypted_key = data[16:]
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        f = Fernet(key)
        
        private_key_b64 = f.decrypt(encrypted_key).decode("utf-8")
        return cls(private_key_b64=private_key_b64)
