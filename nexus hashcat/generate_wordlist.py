#!/usr/bin/env python3

import random

TOTAL_PASSWORDS = 100_000
OUTPUT_FILE = "wordlist.txt"

random.seed(20261127)

first_words = (
    "Blue", "Bright", "Brave", "Calm", "Clever", "Cozy", "Crystal", "Fast",
    "Golden", "Happy", "Lucky", "Magic", "Mighty", "Night", "Ocean", "Quiet",
    "Rapid", "Red", "Royal", "Silver", "Smart", "Snow", "Solar", "Star",
    "Strong", "Sunny", "Super", "Swift", "Wild", "Winter",
)
second_words = (
    "Apple", "Aurora", "Bear", "Bridge", "Comet", "Dragon", "Eagle", "Falcon",
    "Forest", "Garden", "Knight", "Lake", "Lion", "Maple", "Mountain", "Phoenix",
    "River", "Rocket", "Sky", "Storm", "Tiger", "Tower", "Valley", "Voyager",
    "Wave", "Wolf", "Wonder", "World",
)
separators = "@#$!_-.*"


def generate_password():
    password = (
        f"{random.choice(first_words)}"
        f"{random.choice(separators)}"
        f"{random.choice(second_words)}"
        f"{random.choice(separators)}"
        f"{random.randint(1, 10_000)}"
    )

    if len(password) < 16:
        password += random.choice(("Day", "Love", "Pro", "Life", "One"))

    if len(password) > 20:
        password = password[:20]

    return password


def generate_wordlist(amount, output_file=OUTPUT_FILE, append=True):
    if amount <= 0:
        raise ValueError("The password count must be positive")

    passwords = set()
    if append:
        try:
            with open(output_file, "r", encoding="utf-8") as file:
                passwords = {line.strip() for line in file if line.strip()}
        except FileNotFoundError:
            pass

    start_count = len(passwords)
    while len(passwords) - start_count < amount:
        password = generate_password()
        if 16 <= len(password) <= 20:
            passwords.add(password)

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n".join(sorted(passwords)))
        file.write("\n")

    return len(passwords)


def main():
    print("=" * 45)
    print("       NEXUS HASH - WORDLIST GENERATOR")
    print("=" * 45)
    print(f"[*] Target: {TOTAL_PASSWORDS:,} passwords")
    print("[*] Generating human-style passwords...")

    count = generate_wordlist(TOTAL_PASSWORDS)

    print("[+] Generation complete!")
    print(f"[+] Passwords saved: {count:,}")
    print("[+] Length range: 16-20 characters")
    print("[+] Numeric suffix range: 1-10000")
    print(f"[+] Output file: {OUTPUT_FILE}")
    print("[+] NEXUS HASH wordlist ready!")
    print("=" * 45)


if __name__ == "__main__":
    main()
