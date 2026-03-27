from setuptools import setup, find_packages

setup(
    name="btc-analyzer",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "anthropic>=0.40.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",

        "python-dotenv>=1.0.0",
    ],
    python_requires=">=3.10",
)
