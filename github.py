#!/usr/bin/env python3
"""
Ubuntu Git & GitHub Setup Script

This script:
1. Installs Git if not already installed.
2. Configures Git global username and email.
3. Generates an SSH key (Ed25519 or RSA) if none exists.
4. Starts the SSH agent and adds the key.
5. Prints the public key and instructions for GitHub.
6. Optionally tests the SSH connection to GitHub.
"""

import os
import subprocess
import sys
import getpass
import shlex

def run_cmd(cmd, capture_output=False, check=True):
    """Run a shell command and return result."""
    try:
        result = subprocess.run(
            shlex.split(cmd),
            capture_output=capture_output,
            text=True,
            check=check,
            encoding='utf-8'
        )
        return result
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {e.cmd}\nReturn code: {e.returncode}")
        if capture_output:
            print(f"stdout: {e.stdout}")
            print(f"stderr: {e.stderr}")
        sys.exit(1)

def check_sudo():
    """Check if the user can run sudo commands."""
    try:
        subprocess.run(
            ["sudo", "-n", "true"],
            check=True,
            capture_output=True
        )
        return True
    except subprocess.CalledProcessError:
        return False

def install_git():
    """Install Git using apt if not already installed."""
    print("Checking if Git is installed...")
    try:
        subprocess.run(["git", "--version"], check=True, capture_output=True)
        print("Git is already installed.")
        return
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Git not found. Installing...")

    if not check_sudo():
        print("Sudo privileges are required to install Git.")
        print("Please run this script with a user that has sudo access.")
        sys.exit(1)

    # Update package list and install git
    run_cmd("sudo apt update", capture_output=False)
    run_cmd("sudo apt install -y git", capture_output=False)
    print("Git installed successfully.")

def configure_git():
    """Set global Git username and email."""
    print("\n--- Git Configuration ---")
    name = input("Enter your full name for Git commits: ").strip()
    email = input("Enter your email for Git commits: ").strip()

    if not name or not email:
        print("Name and email cannot be empty.")
        sys.exit(1)

    run_cmd(f'git config --global user.name "{name}"')
    run_cmd(f'git config --global user.email "{email}"')
    print("Git global configuration updated.")
    # Optionally set default branch name to main
    run_cmd('git config --global init.defaultBranch main')
    print("Default branch name set to 'main'.")

def generate_ssh_key(email):
    """Generate an Ed25519 SSH key pair if none exists."""
    ssh_dir = os.path.expanduser("~/.ssh")
    os.makedirs(ssh_dir, mode=0o700, exist_ok=True)

    # Check for existing keys
    key_files = ["id_ed25519", "id_rsa", "id_ecdsa", "id_dsa"]
    for key in key_files:
        if os.path.exists(os.path.join(ssh_dir, key)):
            print(f"SSH key found: {key}")
            return os.path.join(ssh_dir, key)

    print("No SSH key found. Generating a new Ed25519 key...")
    key_path = os.path.join(ssh_dir, "id_ed25519")
    # Use -N "" for empty passphrase (user can add later)
    cmd = f'ssh-keygen -t ed25519 -C "{email}" -f "{key_path}" -N ""'
    run_cmd(cmd)
    print("SSH key generated.")
    return key_path

def setup_ssh_agent(key_path):
    """Start ssh-agent and add the SSH key."""
    print("Setting up SSH agent...")
    # Check if agent is already running
    agent_vars = {}
    if "SSH_AUTH_SOCK" in os.environ:
        print("SSH agent is already running.")
    else:
        # Start ssh-agent and export environment variables
        result = run_cmd("ssh-agent -s", capture_output=True)
        # Parse output (typically bash syntax: SSH_AUTH_SOCK=...; export SSH_AUTH_SOCK; ...)
        for line in result.stdout.splitlines():
            if line.startswith("SSH_AUTH_SOCK=") or line.startswith("SSH_AGENT_PID="):
                var, val = line.split("=", 1)
                val = val.split(";")[0]  # remove trailing '; export ...'
                os.environ[var] = val
                agent_vars[var] = val
        print("SSH agent started.")

    # Add key to agent
    run_cmd(f'ssh-add "{key_path}"', capture_output=False)
    print("SSH key added to agent.")

def print_github_instructions(key_path):
    """Display the public key and steps to add it to GitHub."""
    pub_key_path = key_path + ".pub"
    with open(pub_key_path, "r") as f:
        pub_key = f.read().strip()

    print("\n" + "="*60)
    print("GITHUB SSH KEY SETUP")
    print("="*60)
    print("Copy the following SSH public key:\n")
    print(pub_key)
    print("\nSteps to add it to GitHub:")
    print("1. Log in to https://github.com")
    print("2. Go to Settings → SSH and GPG keys")
    print("3. Click 'New SSH Key'")
    print("4. Give it a descriptive title (e.g., 'Ubuntu Laptop')")
    print("5. Paste the public key and save.")
    print("="*60)

def test_ssh_connection():
    """Test SSH connection to GitHub."""
    print("\nTesting SSH connection to GitHub...")
    try:
        result = subprocess.run(
            ["ssh", "-T", "git@github.com"],
            capture_output=True,
            text=True,
            check=False  # don't raise on non-zero exit
        )
        # GitHub returns 'successfully authenticated' even if exit code is 1
        if "successfully authenticated" in result.stderr:
            print("✓ SSH connection to GitHub successful.")
        else:
            print("✗ SSH connection failed. Please check your key and GitHub settings.")
            print(result.stderr)
    except Exception as e:
        print(f"Error testing SSH connection: {e}")

def main():
    print("=== Ubuntu Git & GitHub Setup ===\n")
    install_git()
    configure_git()

    # Retrieve email for SSH key comment
    email = run_cmd("git config --global user.email", capture_output=True).stdout.strip()
    if not email:
        print("Error: Git email not configured. Please rerun configuration.")
        sys.exit(1)

    ssh_key_path = generate_ssh_key(email)
    setup_ssh_agent(ssh_key_path)
    print_github_instructions(ssh_key_path)

    # Optional test
    test_choice = input("\nTest SSH connection to GitHub? (y/N): ").strip().lower()
    if test_choice == 'y':
        test_ssh_connection()

    print("\nSetup complete! You can now clone and push to GitHub repositories via SSH.")

if __name__ == "__main__":
    main()