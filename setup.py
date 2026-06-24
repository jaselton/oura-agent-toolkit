from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="oura-agent-toolkit",
    version="0.2.0",
    author="John Aselton",
    author_email="john@warfightergenetics.com",
    description="Build AI health agents that use Oura Ring data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/jaselton/oura-agent-toolkit",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=[
        "requests>=2.28.0",
        "python-dateutil>=2.8.0",
    ],
    entry_points={
        "console_scripts": [
            "oura-connect=oura_client.cli:main",
        ],
    },
    keywords="oura ring health fitness ai agent biometrics sleep hrv",
    project_urls={
        "Bug Reports": "https://github.com/jaselton/oura-agent-toolkit/issues",
        "Source": "https://github.com/jaselton/oura-agent-toolkit",
        "Warfighter Genetics": "https://warfightergenetics.com",
    },
)
