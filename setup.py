from setuptools import find_packages, setup

setup(
    name="lokal-ai-agent",
    version="0.1.0",
    description="A minimalist PySide6 Desktop GUI Agent for local Ollama AI models",
    author="Lokal AI Team",
    packages=find_packages(),
    install_requires=[
        "PySide6>=6.5.0",
        "requests>=2.31.0",
        "urllib3>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "lokal-ai=main:main",
        ],
    },
    python_requires=">=3.9",
)
