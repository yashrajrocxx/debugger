#!/usr/bin/env python3
"""
ADB Wireless Manager - Professional CLI Tool

A comprehensive command-line interface for managing Android Debug Bridge (ADB)
wireless connections and device operations.

Features:
- Wireless pairing and connection management
- Device listing and selection
- Package management (list, install, uninstall)
- System and user package operations
- Colored output for better readability
- Session logging

Run: python cmd.py
"""

import subprocess
import sys
import os
import datetime
import logging
from typing import List, Tuple, Optional
from colorama import Fore, Back, Style, init

# Initialize colorama for cross-platform colored output
init(autoreset=True)

# ---------------------------
# Configuration
# ---------------------------
ADB = os.path.join("tools", "adb.exe") if os.name == "nt" else "./tools/adb"
ADB_TIMEOUT = 12
PAIR_TIMEOUT = 30
CONNECT_TIMEOUT = 10
INSTALL_TIMEOUT = 120
UNINSTALL_TIMEOUT = 30
LOG_FILENAME = f"adb_session_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

# ---------------------------
# Logging
# ---------------------------
logger = logging.getLogger("adb_cli")
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(LOG_FILENAME, encoding="utf-8")
fh.setLevel(logging.DEBUG)
fh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
logger.addHandler(fh)


# ---------------------------
# CLI Output Helpers
# ---------------------------
def print_banner():
    """Print application banner"""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           {Fore.YELLOW}ADB WIRELESS MANAGER{Fore.CYAN}                              ║
║           {Fore.WHITE}Professional CLI Tool{Fore.CYAN}                              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


# ---------------------------
# Subprocess helper
# ---------------------------
def run_cmd(cmd: List[str], timeout: int = ADB_TIMEOUT) -> Tuple[int, str, str]:
    """Run command; return (rc, stdout, stderr)."""
    print_log("RUN: " + " ".join(cmd))
    try:
        cp = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
        )
        out = cp.stdout or ""
        err = cp.stderr or ""
        print_log(f"RC={cp.returncode} OUT_LEN={len(out)} ERR_LEN={len(err)}")
        return cp.returncode, out, err
    except FileNotFoundError:
        print_error("ADB binary not found. Check ADB path.")
        raise
    except subprocess.TimeoutExpired:
        print_error(f"Command timed out after {timeout}s")
        raise


def print_success(msg: str):
    """Print success message"""
    print(f"{Fore.GREEN}✓ {msg}{Style.RESET_ALL}")
    logger.info(f"SUCCESS: {msg}")


def print_error(msg: str):
    """Print error message"""
    print(f"{Fore.RED}✗ {msg}{Style.RESET_ALL}")
    logger.error(f"ERROR: {msg}")


def print_info(msg: str):
    """Print info message"""
    print(f"{Fore.CYAN}ℹ {msg}{Style.RESET_ALL}")
    logger.info(msg)


def print_warning(msg: str):
    """Print warning message"""
    print(f"{Fore.YELLOW}⚠ {msg}{Style.RESET_ALL}")
    logger.warning(msg)


def print_header(msg: str):
    """Print section header"""
    print(f"\n{Fore.MAGENTA}{'═' * 60}")
    print(f"{Fore.MAGENTA}{msg.center(60)}")
    print(f"{Fore.MAGENTA}{'═' * 60}{Style.RESET_ALL}\n")


def print_log(msg: str):
    """Log message"""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    logger.debug(f"[{ts}] {msg}")


# ---------------------------
# ADB Backend
# ---------------------------
class ADBBackend:
    def __init__(self, adb_path: str = ADB):
        self.adb = adb_path
        self.dry_run = False
        self.selected_serial: Optional[str] = None
        self.last_paired_ip: Optional[str] = None
        self.last_paired_port: Optional[str] = None

    def pair(self, addr_pair: str, pairing_code: str) -> Tuple[bool, str]:
        cmd = [self.adb, "pair", addr_pair]
        if self.dry_run:
            msg = f"[DRY-RUN] {' '.join(cmd)} (would input code {pairing_code})"
            print_warning(msg)
            return True, msg
        try:
            print_info(f"Attempting to pair with {addr_pair}...")
            cp = subprocess.run(
                cmd,
                input=pairing_code + "\n",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=PAIR_TIMEOUT,
            )
        except FileNotFoundError:
            return False, "ADB not found"
        except subprocess.TimeoutExpired:
            return False, "Pairing command timed out"
        out = (cp.stdout or "").strip()
        err = (cp.stderr or "").strip()
        if cp.returncode == 0 and (
            "Successfully paired" in out
            or "Pairing succeeded" in out
            or "paired" in out.lower()
        ):
            # Store IP for auto-connection
            if ":" in addr_pair:
                self.last_paired_ip = addr_pair.split(":")[0]
            return True, out or "paired"
        if cp.returncode == 0 and err:
            if ":" in addr_pair:
                self.last_paired_ip = addr_pair.split(":")[0]
            return True, err
        return False, err or out or f"exit {cp.returncode}"

    def connect(self, hostport: str) -> Tuple[bool, str]:
        cmd = [self.adb, "connect", hostport]
        if self.dry_run:
            msg = f"[DRY-RUN] {' '.join(cmd)}"
            print_warning(msg)
            return True, msg
        try:
            print_info(f"Connecting to {hostport}...")
            rc, out, err = run_cmd(cmd, timeout=CONNECT_TIMEOUT)
        except FileNotFoundError:
            return False, "ADB not found"
        except subprocess.TimeoutExpired:
            return False, "Connect timed out"
        out = (out or "").strip()
        err = (err or "").strip()
        if rc == 0 and (
            "connected" in out.lower() or "already connected" in out.lower()
        ):
            return True, out or "connected"
        if rc == 0 and err:
            return True, err
        return False, err or out or f"exit {rc}"

    def disconnect(self, hostport: Optional[str] = None) -> Tuple[bool, str]:
        cmd = [self.adb, "disconnect"] + ([hostport] if hostport else [])
        if self.dry_run:
            msg = f"[DRY-RUN] {' '.join(cmd)}"
            print_warning(msg)
            return True, msg
        try:
            print_info("Disconnecting device..." if hostport else "Disconnecting all devices...")
            rc, out, err = run_cmd(cmd)
        except FileNotFoundError:
            return False, "ADB not found"
        return rc == 0, (out or err).strip() or f"exit {rc}"

    def list_devices(self) -> List[str]:
        try:
            rc, out, err = run_cmd([self.adb, "devices"])
        except Exception:
            print_error("Failed to run adb devices")
            return []
        lines = (out or "").splitlines()
        devices = []
        for line in lines[1:]:
            if not line.strip():
                continue
            parts = line.split()
            if len(parts) >= 2 and parts[1] == "device":
                devices.append(parts[0])
        return devices

    def list_packages(
        self, serial: str, which: str = "all"
    ) -> Tuple[bool, List[str], str]:
        if which == "system":
            flag = "-s"
        elif which == "user":
            flag = "-3"
        else:
            flag = ""
        args = [self.adb, "-s", serial, "shell", "pm", "list", "packages"]
        if flag:
            args = [self.adb, "-s", serial, "shell", "pm", "list", "packages", flag]
        try:
            print_info(f"Listing {which} packages...")
            rc, out, err = run_cmd(args)
        except subprocess.TimeoutExpired:
            return False, [], "timeout"
        lines = (out or "").splitlines()
        pkgs = [ln.replace("package:", "").strip() for ln in lines if ln.strip()]
        return True, pkgs, (err or "").strip()

    def install_apk(
        self, serial: str, apk_path: str, reinstall: bool = True
    ) -> Tuple[bool, str]:
        if self.dry_run:
            msg = f"[DRY-RUN] adb -s {serial} install {'-r ' if reinstall else ''}{apk_path}"
            print_warning(msg)
            return True, msg
        if not os.path.isfile(apk_path):
            return False, "APK not found"
        args = [self.adb, "-s", serial, "install"]
        if reinstall:
            args.append("-r")
        args.append(apk_path)
        try:
            print_info(f"Installing APK: {os.path.basename(apk_path)}...")
            rc, out, err = run_cmd(args, timeout=INSTALL_TIMEOUT)
        except subprocess.TimeoutExpired:
            return False, "Installation timeout"
        out = (out or "").strip()
        err = (err or "").strip()
        if "Success" in out or "Success" in err:
            return True, out or err
        if rc != 0:
            return False, err or out or f"exit {rc}"
        return False, err or out or "unknown result"

    def uninstall(
        self, serial: str, package: str, system_mode: bool = False
    ) -> Tuple[bool, str]:
        if self.dry_run:
            cmd = (
                f"adb -s {serial} shell pm uninstall --user 0 {package}"
                if system_mode
                else f"adb -s {serial} uninstall {package}"
            )
            msg = f"[DRY-RUN] {cmd}"
            print_warning(msg)
            return True, msg
        if system_mode:
            args = [
                self.adb,
                "-s",
                serial,
                "shell",
                "pm",
                "uninstall",
                "--user",
                "0",
                package,
            ]
            print_info(f"Hiding system package: {package}...")
        else:
            args = [self.adb, "-s", serial, "uninstall", package]
            print_info(f"Uninstalling package: {package}...")
        try:
            rc, out, err = run_cmd(args, timeout=UNINSTALL_TIMEOUT)
        except subprocess.TimeoutExpired:
            return False, "Uninstall timeout"
        out = (out or "").strip()
        err = (err or "").strip()
        if "Success" in out or "Success" in err:
            return True, out or err
        if rc != 0:
            return False, err or out or f"exit {rc}"
        return False, err or out or "unknown result"


# ---------------------------
# CLI Interface
# ---------------------------
class ADBCliApp:
    def __init__(self):
        self.backend = ADBBackend()
        self.last_packages = []
        
    def get_input(self, prompt: str, required: bool = True, default: str = None) -> str:
        """Get user input with colored prompt"""
        while True:
            if default:
                full_prompt = f"{prompt} [{Fore.GREEN}{default}{Fore.YELLOW}]: "
            else:
                full_prompt = f"{prompt}"
            value = input(f"{Fore.YELLOW}{full_prompt}{Style.RESET_ALL}").strip()
            if value:
                return value
            if default:
                return default
            if not required:
                return ""
            print_error("This field is required. Please enter a value.")
    
    def display_menu(self):
        """Display main menu"""
        print_header("MAIN MENU")
        menu_items = [
            ("1", "Pair Device", Fore.CYAN),
            ("2", "Connect Device", Fore.CYAN),
            ("3", "Disconnect Device", Fore.CYAN),
            ("4", "List Connected Devices", Fore.GREEN),
            ("5", "Select Device", Fore.GREEN),
            ("6", "List Packages", Fore.MAGENTA),
            ("7", "Install APK", Fore.MAGENTA),
            ("8", "Uninstall Package", Fore.MAGENTA),
            ("9", "Toggle Dry-Run Mode", Fore.YELLOW),
            ("0", "Exit", Fore.RED),
        ]
        
        for num, label, color in menu_items:
            status = ""
            if num == "9":
                status = f" [{Fore.GREEN}ON{Style.RESET_ALL}]" if self.backend.dry_run else f" [{Fore.RED}OFF{Style.RESET_ALL}]"
            print(f"  {color}[{num}]{Style.RESET_ALL} {label}{status}")
        
        if self.backend.selected_serial:
            print(f"\n{Fore.GREEN}  Selected Device: {self.backend.selected_serial}{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.YELLOW}  No device selected{Style.RESET_ALL}")
    
    def cmd_pair(self):
        """Handle device pairing"""
        print_header("PAIR DEVICE")
        print_info("On your Android device, go to:")
        print(f"  {Fore.WHITE}Settings → Developer Options → Wireless Debugging{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Tap 'Pair device with pairing code'{Style.RESET_ALL}")
        print(f"\n{Fore.CYAN}You'll see something like:{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}IP address: 192.168.1.100{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Port: 37845{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Pairing code: 123456{Style.RESET_ALL}\n")
        
        ip = self.get_input("Enter IP address: ")
        port = self.get_input("Enter pairing port: ")
        addr = f"{ip}:{port}"
        code = self.get_input("Enter pairing code (6 digits): ")
        
        ok, msg = self.backend.pair(addr, code)
        if ok:
            print_success(f"Device paired successfully! {msg}")
            print_info("\n💡 Tip: Now use option [2] to connect. The IP will be auto-filled!")
        else:
            print_error(f"Pairing failed: {msg}")
    
    def cmd_connect(self):
        """Handle device connection"""
        print_header("CONNECT DEVICE")
        
        # Auto-fill IP if available from pairing
        if self.backend.last_paired_ip:
            print_info(f"💡 Using IP from last pairing: {self.backend.last_paired_ip}")
            ip = self.get_input("Enter IP address", default=self.backend.last_paired_ip)
        else:
            print_info("On your Android device, check:")
            print(f"  {Fore.WHITE}Settings → Developer Options → Wireless Debugging{Style.RESET_ALL}")
            print(f"  {Fore.WHITE}Find 'IP address & Port' (usually port 5555){Style.RESET_ALL}\n")
            ip = self.get_input("Enter IP address: ")
        
        port = self.get_input("Enter port", default="5555", required=False)
        if not port:
            port = "5555"
        addr = f"{ip}:{port}"
        
        ok, msg = self.backend.connect(addr)
        if ok:
            self.backend.selected_serial = addr
            print_success(f"Connected successfully! {msg}")
        else:
            print_error(f"Connection failed: {msg}")
    
    def cmd_disconnect(self):
        """Handle device disconnection"""
        print_header("DISCONNECT DEVICE")
        
        if self.backend.selected_serial:
            choice = self.get_input(f"Disconnect {self.backend.selected_serial}? (y/n/all): ").lower()
            if choice == "all":
                addr = None
            elif choice == "y":
                addr = self.backend.selected_serial
            else:
                print_info("Disconnect cancelled.")
                return
        else:
            choice = self.get_input("Disconnect all devices? (y/n): ").lower()
            if choice != "y":
                print_info("Disconnect cancelled.")
                return
            addr = None
        
        ok, msg = self.backend.disconnect(addr)
        if ok:
            if addr and self.backend.selected_serial == addr:
                self.backend.selected_serial = None
            print_success(f"Disconnected! {msg}")
        else:
            print_error(f"Disconnect failed: {msg}")
    
    def cmd_list_devices(self):
        """List connected devices"""
        print_header("CONNECTED DEVICES")
        devices = self.backend.list_devices()
        
        if not devices:
            print_warning("No devices connected.")
        else:
            print_info(f"Found {len(devices)} device(s):\n")
            for idx, dev in enumerate(devices, 1):
                selected = " ← SELECTED" if dev == self.backend.selected_serial else ""
                print(f"  {Fore.GREEN}[{idx}]{Style.RESET_ALL} {dev}{Fore.YELLOW}{selected}{Style.RESET_ALL}")
    
    def cmd_select_device(self):
        """Select a device"""
        print_header("SELECT DEVICE")
        devices = self.backend.list_devices()
        
        if not devices:
            print_warning("No devices available. Connect a device first.")
            return
        
        print_info(f"Available devices:\n")
        for idx, dev in enumerate(devices, 1):
            print(f"  {Fore.GREEN}[{idx}]{Style.RESET_ALL} {dev}")
        
        choice = self.get_input("\nEnter device number: ")
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(devices):
                self.backend.selected_serial = devices[idx]
                print_success(f"Device selected: {self.backend.selected_serial}")
            else:
                print_error("Invalid device number.")
        except ValueError:
            print_error("Please enter a valid number.")
    
    def cmd_list_packages(self):
        """List packages on device"""
        if not self.backend.selected_serial:
            print_error("No device selected. Select a device first.")
            return
        
        print_header("LIST PACKAGES")
        print_info("Select package type:")
        print(f"  {Fore.GREEN}[1]{Style.RESET_ALL} All packages")
        print(f"  {Fore.GREEN}[2]{Style.RESET_ALL} System packages")
        print(f"  {Fore.GREEN}[3]{Style.RESET_ALL} User packages")
        
        choice = self.get_input("\nEnter choice: ")
        which_map = {"1": "all", "2": "system", "3": "user"}
        which = which_map.get(choice, "all")
        
        ok, pkgs, diag = self.backend.list_packages(self.backend.selected_serial, which=which)
        
        if not ok:
            print_error(f"Failed to list packages: {diag}")
            return
        
        # Store packages for later reference
        self.last_packages = pkgs
        
        print_success(f"Found {len(pkgs)} packages:\n")
        for idx, pkg in enumerate(pkgs, 1):
            print(f"  {Fore.CYAN}{idx:4d}.{Style.RESET_ALL} {pkg}")
            if idx % 20 == 0 and idx < len(pkgs):
                cont = self.get_input("\n[Press Enter to continue, 'q' to quit]").lower()
                if cont == 'q':
                    break
        
        print(f"\n{Fore.GREEN}💡 Tip: You can now use package numbers in the uninstall option!{Style.RESET_ALL}")
    
    def cmd_install_apk(self):
        """Install APK on device"""
        if not self.backend.selected_serial:
            print_error("No device selected. Select a device first.")
            return
        
        print_header("INSTALL APK")
        apk_path = self.get_input("Enter APK file path: ")
        
        if not os.path.isfile(apk_path):
            print_error(f"APK file not found: {apk_path}")
            return
        
        ok, msg = self.backend.install_apk(self.backend.selected_serial, apk_path)
        
        if ok:
            print_success(f"APK installed successfully! {msg}")
        else:
            print_error(f"Installation failed: {msg}")
    
    def cmd_uninstall(self):
        """Uninstall package from device"""
        if not self.backend.selected_serial:
            print_error("No device selected. Select a device first.")
            return
        
        print_header("UNINSTALL PACKAGE")
        
        # Check if we have a package list from previous listing
        has_list = hasattr(self, 'last_packages') and self.last_packages
        
        if has_list:
            print_info(f"You can enter package name OR package number(s) from the list.")
            print_info(f"Examples: 'com.example.app' OR '5' OR '5,6,7' for multiple\n")
        
        package_input = self.get_input("Enter package name or number(s): ")
        
        # Parse input - could be numbers, comma-separated numbers, or package name
        packages_to_uninstall = []
        
        if has_list and package_input.replace(',', '').replace(' ', '').isdigit():
            # Input is numeric - parse as package indices
            try:
                indices = [int(x.strip()) for x in package_input.replace(' ', '').split(',')]
                for idx in indices:
                    if 1 <= idx <= len(self.last_packages):
                        packages_to_uninstall.append(self.last_packages[idx - 1])
                    else:
                        print_warning(f"Skipping invalid number: {idx} (out of range)")
                
                if not packages_to_uninstall:
                    print_error("No valid package numbers provided.")
                    return
                
                # Show what will be uninstalled
                print_info(f"\nPackages to uninstall: {len(packages_to_uninstall)}")
                for pkg in packages_to_uninstall:
                    print(f"  {Fore.YELLOW}• {pkg}{Style.RESET_ALL}")
                
                confirm = self.get_input(f"\nContinue? (y/n): ").lower()
                if confirm != 'y':
                    print_info("Uninstall cancelled.")
                    return
            except ValueError:
                print_error("Invalid number format.")
                return
        else:
            # Input is a package name
            packages_to_uninstall = [package_input]
        
        # Ask for uninstall mode once
        print_info("\nSelect uninstall mode:")
        print(f"  {Fore.GREEN}[1]{Style.RESET_ALL} User app (normal uninstall)")
        print(f"  {Fore.GREEN}[2]{Style.RESET_ALL} System app (hide for user 0)")
        
        choice = self.get_input("\nEnter choice: ")
        system_mode = choice == "2"
        
        # Uninstall packages
        success_count = 0
        fail_count = 0
        
        for package in packages_to_uninstall:
            ok, msg = self.backend.uninstall(self.backend.selected_serial, package, system_mode=system_mode)
            
            if ok:
                print_success(f"✓ Uninstalled: {package}")
                success_count += 1
            else:
                print_error(f"✗ Failed: {package} - {msg}")
                fail_count += 1
        
        # Summary
        print(f"\n{Fore.MAGENTA}{'═' * 60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}Successful: {success_count}{Style.RESET_ALL} | {Fore.RED}Failed: {fail_count}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'═' * 60}{Style.RESET_ALL}")
    
    def cmd_toggle_dry_run(self):
        """Toggle dry-run mode"""
        self.backend.dry_run = not self.backend.dry_run
        status = f"{Fore.GREEN}ENABLED{Style.RESET_ALL}" if self.backend.dry_run else f"{Fore.RED}DISABLED{Style.RESET_ALL}"
        print_info(f"Dry-run mode: {status}")
        if self.backend.dry_run:
            print_warning("Commands will be simulated without actual execution.")
    
    def run(self):
        """Main application loop"""
        print_banner()
        print_info(f"Session log: {LOG_FILENAME}\n")
        
        while True:
            try:
                self.display_menu()
                print()
                choice = input(f"{Fore.YELLOW}Enter your choice: {Style.RESET_ALL}").strip()
                print()
                
                if choice == "0":
                    print_info("Exiting ADB Wireless Manager...")
                    print(f"{Fore.CYAN}Thank you for using ADB Wireless Manager!{Style.RESET_ALL}\n")
                    sys.exit(0)
                elif choice == "1":
                    self.cmd_pair()
                elif choice == "2":
                    self.cmd_connect()
                elif choice == "3":
                    self.cmd_disconnect()
                elif choice == "4":
                    self.cmd_list_devices()
                elif choice == "5":
                    self.cmd_select_device()
                elif choice == "6":
                    self.cmd_list_packages()
                elif choice == "7":
                    self.cmd_install_apk()
                elif choice == "8":
                    self.cmd_uninstall()
                elif choice == "9":
                    self.cmd_toggle_dry_run()
                else:
                    print_error("Invalid choice. Please try again.")
                
                input(f"\n{Fore.CYAN}[Press Enter to continue]{Style.RESET_ALL}")
                print("\n" * 2)
                
            except KeyboardInterrupt:
                print(f"\n\n{Fore.YELLOW}Operation cancelled by user.{Style.RESET_ALL}")
                confirm = input(f"{Fore.YELLOW}Exit application? (y/n): {Style.RESET_ALL}").lower()
                if confirm == "y":
                    print(f"\n{Fore.CYAN}Thank you for using ADB Wireless Manager!{Style.RESET_ALL}\n")
                    sys.exit(0)
                print()
            except Exception as e:
                print_error(f"Unexpected error: {e}")
                logger.exception("Unexpected error in main loop")


# ---------------------------
# Entry Point
# ---------------------------
def main():
    """Application entry point"""
    try:
        app = ADBCliApp()
        app.run()
    except Exception as e:
        print_error(f"Fatal error: {e}")
        logger.exception("Fatal error")
        sys.exit(1)


if __name__ == "__main__":
    main()