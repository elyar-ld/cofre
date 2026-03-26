# 🔐 Cofre — CLI Password Manager

A minimal, secure CLI password manager. All credentials are encrypted with a master password using AES-128 via Fernet (PBKDF2-HMAC-SHA256 key derivation, 100 000 iterations).

---

## Features

- Securely store and manage credentials for multiple services
- All passwords encrypted with your master password (never stored)
- Copy passwords to clipboard without displaying them
- Add, get, edit, delete, and search credentials
- Change master password securely (verifies old password first)
- Data stored in `~/.cofre/` — consistent across any directory

---

## Installation

### Option 1 — Run directly

```bash
# 1. Clone the repo
git clone https://github.com/your-username/cofre.git
cd cofre

# 2. (Recommended) Create a virtual environment
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # macOS / Linux / Ubuntu

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python main.py
```

> **Ubuntu / Linux:** `pyperclip` requires a clipboard backend. Install one before running:
> ```bash
> sudo apt install xclip
> ```

### Option 2 — Install as a global CLI tool

```bash
pip install .
cofre
```

To uninstall:

```bash
pip uninstall cofre-cli
```

---

## Usage

```
cofre> help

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
```

---

## Project Structure

```
cofre/
├── cofre/
│   ├── __init__.py        # Package metadata (version)
│   ├── __main__.py        # Entry point for `python -m cofre`
│   ├── cli.py             # Command-line interface
│   ├── cofre_manager.py   # Vault file management and encryption
│   └── crypto_utils.py    # Key derivation utilities
├── tests/
│   ├── test_cofre_manager.py
│   └── test_crypto_utils.py
├── main.py                # Entry point for `python main.py`
├── pyproject.toml         # Modern packaging config (PEP 517/518)
├── requirements.txt       # Runtime dependencies
├── requirements-dev.txt   # Dev/test dependencies
└── .gitignore
```

---

## Development

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

---

## Security Notes

- The master password is **never stored** — only used to derive the encryption key.
- Key derivation uses **PBKDF2-HMAC-SHA256** with 100 000 iterations and a random 16-byte salt.
- The vault file is stored at `~/.cofre/vault.dat`.
- Changing the master password **verifies the old password** before re-encrypting.
- The clipboard may be accessible to other applications on your system.

---

## License

MIT
