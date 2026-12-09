#!/usr/bin/env python3
import paramiko
import argparse
import sys
import ftplib
import logging
from concurrent.futures import ThreadPoolExecutor
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)

# CRITICAL FIX: Disable Paramiko's default logging to stop the red tracebacks!
logging.getLogger("paramiko").setLevel(logging.CRITICAL)
logging.getLogger("paramiko.transport").setLevel(logging.CRITICAL)

found_creds = []

def try_ssh_login(ip, username, password):
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        # Added banner_timeout to prevent connection drops
        ssh.connect(ip, port=22, username=username, password=password, timeout=5, banner_timeout=5)
        return True
    except Exception:
        return False
    finally:
        ssh.close()

def try_ftp_login(ip, username, password):
    try:
        ftp = ftplib.FTP(ip, timeout=5)
        ftp.login(username, password)
        ftp.quit()
        return True
    except Exception:
        return False

def attempt_login(ip, protocol, username, password):
    success = False
    if protocol.lower() == "ssh":
        success = try_ssh_login(ip, username, password)
    elif protocol.lower() == "ftp":
        success = try_ftp_login(ip, username, password)

    if success:
        print(f"{Fore.GREEN}[+] SUCCESS! {protocol.upper()} | {username}:{password}{Style.RESET_ALL}")
        found_creds.append(f"{protocol.upper()} | {username}:{password}")
        with open("found_creds.txt", "a") as f:
            f.write(f"{ip} -> {protocol.upper()} | {username}:{password}\n")
    else:
        print(f"{Fore.RED}[-] Failed: {password}{Style.RESET_ALL}")

def main():
    parser = argparse.ArgumentParser(description="AuthBuster V2 - Multi-Protocol Credential Auditor")
    parser.add_argument("-t", "--target", required=True, help="Target IP address")
    parser.add_argument("-u", "--user", required=True, help="Target Username")
    parser.add_argument("-w", "--wordlist", required=True, help="Path to password wordlist")
    parser.add_argument("-p", "--protocol", required=True, choices=['ssh', 'ftp'], help="Protocol (ssh or ftp)")
    args = parser.parse_args()

    print(f"{Fore.CYAN}========================================")
    print(f"      AuthBuster V2 - Multi-Protocol     ")
    print(f"========================================{Style.RESET_ALL}")
    print(f"[*] Target: {args.target}")
    print(f"[*] Protocol: {args.protocol.upper()}")
    print(f"[*] Username: {args.user}")

    try:
        with open(args.wordlist, "r") as f:
            passwords = f.read().splitlines()
    except FileNotFoundError:
        print(f"{Fore.RED}[!] Wordlist not found: {args.wordlist}{Style.RESET_ALL}")
        sys.exit(1)

    print(f"[*] Loaded {len(passwords)} passwords. Starting Audit...\n")

    # Reduced threads to 2 to prevent SSH server from blocking the connection
    with ThreadPoolExecutor(max_workers=2) as executor:
        for password in passwords:
            executor.submit(attempt_login, args.target, args.protocol, args.user, password)

    print(f"\n{Fore.CYAN}[*] Audit Complete.{Style.RESET_ALL}")
    if found_creds:
        print(f"{Fore.GREEN}[+] Found {len(found_creds)} valid credentials! Saved to found_creds.txt{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}[-] No valid credentials found.{Style.RESET_ALL}")

if __name__ == "__main__":
    main()