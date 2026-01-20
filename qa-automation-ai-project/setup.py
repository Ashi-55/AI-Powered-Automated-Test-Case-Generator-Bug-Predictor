from setuptools import setup, find_packages

setup(
    name="qa-automation-ai",
    version="1.0.0",
    description="AI-Powered Automated Test Case Generator & Bug Predictor",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pytest>=7.4.3",
        "scikit-learn>=1.3.2",
        "numpy>=1.24.3",
        "pandas>=2.0.3",
        "pyyaml>=6.0.1",
        "requests>=2.31.0",
        "gitpython>=3.1.37",
    ],
    entry_points={
        "console_scripts": [
            "qa-generator=src.cli:main",
        ],
    },
)
