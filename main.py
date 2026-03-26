from cofre.cofre_manager import CofreManager
from cofre.cli import CofreCLI


def main():
    manager = CofreManager()
    cli = CofreCLI(manager)
    cli.start()


if __name__ == "__main__":
    main()
