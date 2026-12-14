"""Setup-скрипт для установки FlowSort через pip."""
from setuptools import setup, find_packages
from pathlib import Path

long_description = Path("README.md").read_text(encoding="utf-8") if Path("README.md").exists() else ""

setup(
    name="flowsort",
    version="1.0.0",
    description="Цифровая гигиена: сортировка файлов, поиск дубликатов, фокус-режим",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Boss",
    license="MIT",
    packages=find_packages(where="."),
    package_dir={"": "."},
    include_package_data=True,
    install_requires=[
        "customtkinter>=5.2.0",
        "pillow>=10.0.0",
        "fpdf2>=2.7.0",
        "darkdetect>=0.8.0",
    ],
    entry_points={
        "console_scripts": [
            "flowsort=src.main:main",
        ],
    },
    python_requires=">=3.9",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Environment :: X11 Applications",
        "Environment :: Win32 (MS Windows)",
    ],
)
