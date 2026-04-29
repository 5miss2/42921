import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cli.menu import CarpoolCLI


def main():
    cli = CarpoolCLI()
    cli.run()


if __name__ == "__main__":
    main()
