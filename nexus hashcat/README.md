# Nexus Hash Password Testing Suite

A local terminal application for generating synthetic human-style test passwords and auditing hashes with a local wordlist.

Use this project only on systems and accounts you own or are explicitly authorized to test.

## Features

- Generates synthetic passwords with 16–20 characters
- Uses memorable word patterns and numeric suffixes from 1–10000
- Appends to or replaces a wordlist
- Audits MD5, SHA-1, SHA-256, and SHA-512 hashes
- Displays wordlist size, uniqueness, and length statistics
- Runs on Windows and Linux

## Requirements

- Python 3.10 or later
- A terminal with a monospace font
- Internet access only if installing the dependency

## Linux setup

Ubuntu/Debian users may need to install Python first:

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
chmod +x main.py generate_wordlist.py run.sh
```

Run the application:

```bash
./run.sh
```

Or run it directly:

```bash
python3 main.py
```

## Windows setup

Open PowerShell in the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run:

```powershell
python main.py
```

## Menu options

1. Generate synthetic human-style passwords
2. Audit a hash using a local wordlist
3. Inspect a wordlist

## Generate a wordlist directly

Linux:

```bash
python3 generate_wordlist.py
```

Windows:

```powershell
python generate_wordlist.py
```

The script creates or adds 100,000 synthetic passwords to `wordlist.txt`.

## Create a test hash

Use Python so the command works consistently on Linux and Windows:

```bash
python3 -c "import hashlib; print(hashlib.sha256(b'examplePassword123').hexdigest())"
python3 -c "import hashlib; print(hashlib.sha1(b'examplePassword123').hexdigest())"
python3 -c "import hashlib; print(hashlib.md5(b'examplePassword123').hexdigest())"
python3 -c "import hashlib; print(hashlib.sha512(b'examplePassword123').hexdigest())"
```

On Windows, replace `python3` with `python` if needed.

Then choose menu option `2`, enter the hash, and select `wordlist.txt`.

## Public OSINT searches

The app also provides read-only public search helpers:

- **Username search**: performs best-effort HTTP checks against public profile URLs on GitHub, GitLab, Reddit, X, Instagram, TikTok, YouTube, Twitch, Pinterest, Medium, Tumblr, Flickr, Steam, Scratch, Dev.to, and Keybase.
- **Name search**: generates public search URLs for DuckDuckGo, Google, Bing, Brave, and LinkedIn.

The username checker is not definitive. A successful response can be a login page, redirect, reserved-name page, or a profile belonging to someone else. Login walls and anti-bot systems can also prevent verification. Search engine URLs should be opened manually and reviewed for context.

Use OSINT features only for public information and only for lawful, authorized investigations.

## Important

The wordlist is synthetic and does not contain passwords collected from real leaks or credential dumps. The app only processes a hash locally and does not send test data to an external service.
