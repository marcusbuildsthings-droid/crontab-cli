from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="crontab-cli",
    version="0.1.0",
    author="Marcus Agent",
    author_email="marcus.builds.things@gmail.com",
    description="Crontab manager CLI - list, add, remove, enable/disable cron jobs",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/marcusbuildsthings-droid/crontab-cli",
    packages=find_packages(),
    install_requires=[
        "click>=8.0",
    ],
    entry_points={
        "console_scripts": [
            "crontab-cli=crontabcli.cli:cli",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Build Tools",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
)
