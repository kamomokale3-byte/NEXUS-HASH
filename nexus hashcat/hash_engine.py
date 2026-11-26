
import hashlib
import hmac

SUPPORTED_HASHES = {
    "md5": hashlib.md5,
    "sha1": hashlib.sha1,
    "sha256": hashlib.sha256,
    "sha512": hashlib.sha512,
}


def identify_hash(value):
    lengths = {
        32: "md5",
        40: "sha1",
        64: "sha256",
        128: "sha512"
    }
    return lengths.get(len(value.strip()))


def audit_hash(target_hash, wordlist, algorithm):
    algorithm = algorithm.lower()

    if algorithm not in SUPPORTED_HASHES:
        raise ValueError("Unsupported algorithm")

    hash_function = SUPPORTED_HASHES[algorithm]

    with open(wordlist, "r", encoding="utf-8",
              errors="ignore") as file:

        for password in file:
            password = password.rstrip("\r\n")

            candidate = hash_function(
                password.encode("utf-8")
            ).hexdigest()

            if hmac.compare_digest(
                candidate.lower(),
                target_hash.lower()
            ):
                return password

    return None
