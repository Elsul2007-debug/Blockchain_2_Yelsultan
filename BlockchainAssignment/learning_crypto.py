import random

from sha256 import sha256


def modexp(base, exponent, modulus):
    if modulus <= 0 or exponent < 0:
        raise ValueError("Invalid modular exponentiation arguments")
    result = 1 % modulus
    base %= modulus
    while exponent:
        if exponent % 2:
            result = (result * base) % modulus
        base = (base * base) % modulus
        exponent //= 2
    return result


def gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def inverse(a, m):
    old_r, r = a, m
    old_s, s = 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
    if old_r != 1:
        raise ValueError("No modular inverse")
    return old_s % m


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    divisor = 3
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 2
    return True


def prime():
    while True:
        candidate = random.randrange(100001, 500000, 2)
        if is_prime(candidate):
            return candidate


def generate_key():
    while True:
        p, q = prime(), prime()
        if p == q:
            continue
        n = p * q
        phi = (p - 1) * (q - 1)
        e = 65537
        if gcd(e, phi) == 1:
            return {"n": n, "e": e, "d": inverse(e, phi)}


def address(key):
    return str(key["n"]) + ":" + str(key["e"])


def public_key(address):
    n, e = (int(value) for value in address.split(":"))
    if n <= 2 or e <= 1:
        raise ValueError("Invalid public key")
    return n, e


def encrypt_number(number, address):
    n, e = public_key(address)
    if not 0 <= number < n:
        raise ValueError("Number outside RSA modulus")
    return modexp(number, e, n)


def decrypt_number(number, key):
    if not 0 <= number < key["n"]:
        raise ValueError("Ciphertext outside RSA modulus")
    return modexp(number, key["d"], key["n"])


def sign(message, key):
    digest = int(sha256(message), 16) % key["n"]
    return modexp(digest, key["d"], key["n"])


def verify_signature(message, signature, address):
    try:
        n, e = public_key(address)
        if type(signature) is not int or not 0 <= signature < n:
            return False
        digest = int(sha256(message), 16) % n
        return modexp(signature, e, n) == digest
    except (TypeError, ValueError, AttributeError):
        return False
