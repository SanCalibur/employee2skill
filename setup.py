"""
employee2skill - 员工能力萃取与可替代率评估系统
"""
from setuptools import setup, find_packages

setup(
    name="employee2skill",
    version="2.0.0",
    description="员工能力萃取与可替代率评估系统",
    author="Your Team",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "pydantic>=2.0",
        "pyyaml>=6.0",
        "requests>=2.28",
        "python-dateutil>=2.8",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
        ],
        "pdf": [
            "reportlab>=4.0",
        ],
        "excel": [
            "openpyxl>=3.1",
        ],
    },
)