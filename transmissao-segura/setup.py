from setuptools import setup, find_packages
from pathlib import Path

this_directory = Path(__file__).parent
try:
    long_description = (this_directory / "README.md").read_text(encoding="utf-8")
except FileNotFoundError:
    long_description = "Sistema profissional de transmissão segura de ficheiros"

setup(
    name="transmissao-segura",
    version="4.0.0",
    author="Sistema de Transmissão Segura",
    description="Sistema profissional de transmissão segura de ficheiros com SSH",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: System :: Networking",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=["paramiko>=2.11.0"],
    extras_require={
        "gui": ["tkinterdnd2>=0.3.0"],
        "dev": ["pytest>=7.0.0", "pytest-cov>=3.0.0", "black>=22.0.0", "flake8>=4.0.0", "mypy>=0.950"],
    },
    entry_points={
        "console_scripts": [
            "ts-servidor=transmissao_segura.gui.servidor_gui:main",
            "ts-cliente=transmissao_segura.gui.cliente_gui:main",
        ],
    },
)
