"""Setup configuration for VulnAutomate."""

from setuptools import setup, find_packages

setup(
    name="VulnAutomate",
    version="0.1.0",
    description="AI-powered Prisma vulnerability automation with intelligent classification and remediation",
    author="Security Automation Team",
    author_email="security@example.com",
    packages=find_packages(),
    install_requires=[
        "pandas>=2.0.0",
        "anthropic>=0.7.0",
        "openpyxl>=3.10.0",
    ],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "vulnautomate=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Security",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
