from cofre.cli import CofreCLI
from cofre.cofre_manager import CofreManager

def main():
    manager = CofreManager()
    cli = CofreCLI(manager)
    cli.start()

if __name__ == "__main__":
    main()
