#!/usr/bin/env python3
import paramiko
import argparse
import sys
import time

def try_ssh_login(ip, username, password):
    """Attempts to login via SSH with the given credentials."""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        # 3 second timeout for the connection attempt
        ssh.connect(ip, port=22, username=username, password=password, timeout=3)
        return True
    except paramiko.AuthenticationException:
        return False
    except Exception as e:
        return False
    finally:
        ssh.close()

def main():
    parser = argparse.ArgumentParser(description="AuthBuster - SSH Password Auditor")
    parser.add_argument("-t", "--target", required=True, help="Target IP address")
    parser.add_argument("-u", "--user", required=True, help="Target Username (e.g., root, admin)")
    parser.add_argument("-w", "--wordlist", required=True, help="Path to password wordlist")
    args = parser.parse_args()

    print("========================================")
    print("      AuthBuster - SSH Auditor          ")
    print("========================================")
    print(f"[*] Target: {args.target}")
    print(f"[*] Username: {args.user}")

    try:
        with open(args.wordlist, "r") as f:
            passwords = f.read().splitlines()
    except FileNotFoundError:
        print(f"[!] Wordlist not found: {args.wordlist}")
        sys.exit(1)

    print(f"[*] Loaded {len(passwords)} passwords from wordlist.\n")

    for password in passwords:
        print(f"[*] Trying password: {password}")
        if try_ssh_login(args.target, args.user, password):
            print(f"\n[+] SUCCESS! Password found for '{args.user}': {password}")
            sys.exit(0)
            time.sleep(1)
            
    print("\n[-] No valid password found in the wordlist.")

if __name__ == "__main__":
    main()