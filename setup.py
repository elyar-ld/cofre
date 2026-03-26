from setuptools import setup, find_packages

setup(
    name="cofre-cli",
    version="1.0.0",
    description="A secure CLI password manager (Cofre)",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        "cryptography",
        "pyperclip"
    ],
    entry_points={
        "console_scripts": [
            "cofre = cofre.__main__:main"
        ]
    },
    python_requires=">=3.7",
)