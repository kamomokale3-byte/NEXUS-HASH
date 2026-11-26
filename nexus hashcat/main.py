#!/usr/bin/env python3

import os
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from generate_wordlist import generate_wordlist
from hash_engine import audit_hash, identify_hash
from osint_tools import build_name_searches, check_username, normalize_username

console = Console()


def banner():
    console.clear()
    logo = """
███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
"""
    console.print(
        Panel(
            Text(logo, style="bold cyan", justify="center"),
            title="[bold green]PASSWORD TESTING SUITE[/]",
            subtitle="Synthetic data only",
            border_style="bright_blue",
        )
    )


def show_menu():
    table = Table(box=box.ROUNDED, border_style="cyan")
    table.add_column("OPTION", style="bold yellow", width=8)
    table.add_column("ACTION", style="cyan")
    table.add_row("1", "Generate synthetic human-style passwords")
    table.add_row("2", "Audit a hash using a local wordlist")
    table.add_row("3", "Show wordlist details")
    table.add_row("4", "Username OSINT search")
    table.add_row("5", "Name OSINT search")
    table.add_row("Q", "Quit")
    console.print(table)


def generate_menu():
    console.print("\n[bold cyan]GENERATE WORDLIST[/]")

    while True:
        amount_text = console.input("Number of passwords [100000]: ").strip()
        if not amount_text:
            amount = 100_000
            break
        try:
            amount = int(amount_text)
            if amount > 0:
                break
        except ValueError:
            pass
        console.print("[red]Enter a positive whole number.[/]")

    output = console.input("Output file [wordlist.txt]: ").strip()
    if not output:
        output = "wordlist.txt"

    append_text = console.input("Append to existing file? [Y/n]: ").strip().lower()
    append = append_text != "n"

    console.print("\n[cyan][*] Generating passwords...[/]")
    try:
        count = generate_wordlist(amount, output, append=append)
        console.print(f"[green][+] Saved {count:,} total unique passwords to {output}[/]")
    except OSError as error:
        console.print(f"[bold red]Could not write the wordlist: {error}[/]")


def audit_menu():
    console.print("\n[bold cyan]HASH AUDIT[/]")
    target = console.input("Enter test hash: ").strip()

    algorithm = identify_hash(target)
    if not algorithm:
        console.print("[bold red]Unsupported hash format. Use MD5, SHA-1, SHA-256, or SHA-512.[/]")
        return

    console.print(f"[green][+] Detected algorithm: {algorithm.upper()}[/]")

    wordlist = console.input("Wordlist path [wordlist.txt]: ").strip()
    if not wordlist:
        wordlist = "wordlist.txt"

    if not os.path.isfile(wordlist):
        console.print("[bold red]Wordlist not found.[/]")
        return

    console.print("\n[cyan][*] Starting authorized local audit...[/]")
    try:
        match = audit_hash(target, wordlist, algorithm)
        if match is None:
            console.print("[yellow][-] No match found in wordlist.[/] ")
        else:
            console.print(Panel(f"[bold green]MATCH FOUND: {match}[/]", border_style="green"))
    except (OSError, ValueError) as error:
        console.print(f"[bold red]Audit failed: {error}[/]")


def osint_username_menu():
    console.print("\n[bold cyan]USERNAME OSINT SEARCH[/]")
    username = normalize_username(console.input("Username: ").strip())

    if not username:
        console.print("[bold red]A username is required.[/]")
        return

    console.print("[cyan][*] Checking public profile URLs...[/]")
    try:
        _, results = check_username(username)
    except (OSError, ValueError) as error:
        console.print(f"[bold red]OSINT check failed: {error}[/]")
        return

    table = Table(box=box.ROUNDED, border_style="cyan")
    table.add_column("PLATFORM", style="cyan")
    table.add_column("RESULT", style="yellow")
    table.add_column("URL", style="green")

    for platform, result, url in results:
        table.add_row(platform, result, url)

    console.print(table)
    console.print("[dim]Results are leads only: login pages, redirects, and reserved names can cause false positives.[/]")


def osint_name_menu():
    console.print("\n[bold cyan]NAME OSINT SEARCH[/]")
    name = console.input("Full name or location-enhanced name: ").strip()

    if not name:
        console.print("[bold red]A name is required.[/]")
        return

    table = Table(box=box.ROUNDED, border_style="cyan")
    table.add_column("SEARCH ENGINE", style="cyan")
    table.add_column("PUBLIC SEARCH URL", style="green")

    for engine, url in build_name_searches(name):
        table.add_row(engine, url)

    console.print(table)
    console.print("[dim]Open public search URLs manually; add location, employer, or domain only where relevant and authorized.[/]")


def wordlist_details():
    console.print("\n[bold cyan]WORDLIST DETAILS[/]")
    path = console.input("Wordlist path [wordlist.txt]: ").strip() or "wordlist.txt"

    try:
        file_path = Path(path)
        if not file_path.is_file():
            console.print("[bold red]Wordlist not found.[/]")
            return

        passwords = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        passwords = [item for item in passwords if item]
        lengths = [len(item) for item in passwords]

        table = Table(box=box.ROUNDED, border_style="cyan")
        table.add_column("DETAIL", style="cyan")
        table.add_column("VALUE", style="green")
        table.add_row("File", str(file_path.resolve()))
        table.add_row("Password count", f"{len(passwords):,}")
        table.add_row("Unique passwords", f"{len(set(passwords)):,}")
        table.add_row("Minimum length", str(min(lengths)) if lengths else "0")
        table.add_row("Maximum length", str(max(lengths)) if lengths else "0")
        table.add_row("Size", f"{file_path.stat().st_size:,} bytes")
        console.print(table)
    except OSError as error:
        console.print(f"[bold red]Could not inspect wordlist: {error}[/]")


def main():
    while True:
        banner()
        show_menu()
        choice = console.input("\n[bold yellow]Choose an option: [/]").strip().lower()

        if choice == "1":
            generate_menu()
        elif choice == "2":
            audit_menu()
        elif choice == "3":
            wordlist_details()
        elif choice == "4":
            osint_username_menu()
        elif choice == "5":
            osint_name_menu()
        elif choice == "q":
            console.print("[cyan]Goodbye.[/]")
            return
        else:
            console.print("[red]Unknown option.[/]")

        console.input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
