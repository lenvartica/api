"""PBKDF2 password hasher in pure Python for Cloudflare Python Workers.

Pyodide's hashlib has no pbkdf2_hmac (no OpenSSL), so Django's default hasher fails there. This computes
standard PBKDF2-HMAC-SHA256 with hashlib/hmac primitives that do exist. It is far slower than OpenSSL, so
the iteration count is lower than Django's default (about 1,000,000). Raise it if your Worker CPU limit allows.
"""
import base64, hashlib, hmac, struct
from django.contrib.auth.hashers import PBKDF2PasswordHasher


def pbkdf2_sha256(password, salt, iterations, dklen=32):
    """Standard PBKDF2-HMAC-SHA256 (RFC 8018); output matches hashlib.pbkdf2_hmac."""
    if len(password) > 64:
        password = hashlib.sha256(password).digest()
    key = password.ljust(64, b'\0')
    inner = hashlib.sha256(bytes(b ^ 0x36 for b in key))
    outer = hashlib.sha256(bytes(b ^ 0x5c for b in key))
    blocks = []
    for index in range(1, -(-dklen // 32) + 1):
        h = inner.copy(); h.update(salt + struct.pack('>I', index))
        o = outer.copy(); o.update(h.digest())
        u = o.digest()
        result = int.from_bytes(u, 'big')
        for _ in range(iterations - 1):
            h = inner.copy(); h.update(u)
            o = outer.copy(); o.update(h.digest())
            u = o.digest()
            result ^= int.from_bytes(u, 'big')
        blocks.append(result.to_bytes(32, 'big'))
    return b''.join(blocks)[:dklen]


class PurePBKDF2Hasher(PBKDF2PasswordHasher):
    algorithm = 'pbkdf2_sha256_py'
    iterations = 60000

    def encode(self, password, salt, iterations=None):
        self._check_encode_args(password, salt)
        iterations = iterations or self.iterations
        digest = pbkdf2_sha256(password.encode(), salt.encode(), int(iterations))
        return '%s$%d$%s$%s' % (self.algorithm, iterations, salt, base64.b64encode(digest).decode('ascii').strip())
