import getpass
import sys
import pyperclip
from cryptography.fernet import InvalidToken

from .cofre_manager import CofreManager


class CofreCLI:
    def __init__(self, manager: CofreManager):
        self.manager = manager
        self.data = None
        self.fernet = None

    def prompt_password(self, prompt: str) -> str:
        return getpass.getpass(prompt)

    def start(self) -> None:
        self.manager.init_cofre(self.prompt_password("Create a master password: "))
        password = self.prompt_password("🔑 Master password: ")
        try:
            self.data, self.fernet = self.manager.load_cofre(password)
        except InvalidToken:
            print("❌ Incorrect master password.")
            sys.exit(1)
        self.cmd_loop()

    def cmd_loop(self) -> None:
        while True:
            try:
                cmd = input("\ncofre> ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n👋 Goodbye.")
                break

            dispatch = {
                "ls":     self.cmd_ls,
                "add":    self.cmd_add,
                "get":    self.cmd_get,
                "copy":   self.cmd_copy,
                "del":    self.cmd_del,
                "edit":   self.cmd_edit,
                "search": self.cmd_search,
                "passwd": self.cmd_change_master,
                "help":   self.cmd_help,
            }
            if cmd in ("exit", "quit"):
                print("👋 Goodbye.")
                break
            elif cmd in dispatch:
                dispatch[cmd]()
            elif cmd:
                print("Unknown command. Type 'help' for available commands.")

    # ── Commands ──────────────────────────────────────────────────────────

    def cmd_ls(self) -> None:
        if not self.data:
            print("(no credentials stored)")
            return
        for key in sorted(self.data.keys()):
            print(f"  • {key}")

    def cmd_add(self) -> None:
        name = input("Service name (e.g. github): ").strip()
        if not name:
            print("❌ Service name cannot be empty.")
            return
        if name in self.data:
            print(f"⚠️  '{name}' already exists. Use 'edit' to modify it.")
            return
        username = input("Username: ").strip()
        password = self.prompt_password("Password/token: ")
        self.data[name] = {"username": username, "password": password}
        self.manager.save_cofre(self.data, self.fernet)
        print("✅ Saved.")

    def cmd_get(self) -> None:
        name = input("Service name: ").strip()
        if name in self.data:
            print(f"  Username : {self.data[name]['username']}")
            print(f"  Password : {self.data[name]['password']}")
        else:
            print(f"❌ '{name}' not found.")

    def cmd_copy(self) -> None:
        name = input("Service name: ").strip()
        if name in self.data:
            pyperclip.copy(self.data[name]["password"])
            print("📋 Password copied to clipboard.")
        else:
            print(f"❌ '{name}' not found.")

    def cmd_del(self) -> None:
        name = input("Service name: ").strip()
        if name not in self.data:
            print(f"❌ '{name}' not found.")
            return
        confirm = input(f"⚠️  Delete '{name}'? [y/N]: ").strip().lower()
        if confirm == "y":
            del self.data[name]
            self.manager.save_cofre(self.data, self.fernet)
            print("🗑  Deleted.")
        else:
            print("Cancelled.")

    def cmd_edit(self) -> None:
        name = input("Service name: ").strip()
        if name not in self.data:
            print(f"❌ '{name}' not found.")
            return
        print(f"  Current username: {self.data[name]['username']}")
        print("  (current password hidden)")
        new_username = input("New username (leave blank to keep): ").strip()
        new_password = self.prompt_password("New password/token (leave blank to keep): ")
        if new_username:
            self.data[name]["username"] = new_username
        if new_password:
            self.data[name]["password"] = new_password
        self.manager.save_cofre(self.data, self.fernet)
        print("✅ Updated.")

    def cmd_search(self) -> None:
        query = input("Search: ").strip().lower()
        matches = [k for k in self.data if query in k.lower()]
        if matches:
            for k in sorted(matches):
                print(f"  • {k}")
        else:
            print("No matches found.")

    def cmd_change_master(self) -> None:
        old_password = self.prompt_password("Current master password: ")
        new_password = self.prompt_password("New master password: ")
        confirm = self.prompt_password("Confirm new master password: ")
        if new_password != confirm:
            print("❌ Passwords do not match.")
            return
        try:
            self.manager.change_master_password(self.data, old_password, new_password)
            print("✅ Master password updated. Please log in again.")
            sys.exit(0)
        except InvalidToken:
            print("❌ Incorrect current password. Master password not changed.")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

    def cmd_help(self) -> None:
        print("""
🔐 Cofre — CLI Password Manager

Commands:
  ls      List all saved services
  add     Add a new credential
  get     Show username and password for a service
  copy    Copy password to clipboard
  del     Delete a credential (with confirmation)
  edit    Edit username and/or password for a service
  search  Search services by name
  passwd  Change the master password
  help    Show this help
  exit    Exit the program
""")