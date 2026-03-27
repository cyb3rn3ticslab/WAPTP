from setuptools import setup, find_packages

setup(
    name="waptp-shared",
    version="0.1.0",
    description="Shared schemas and contracts for WAPTP",
    packages=find_packages(),
    install_requires=[
        "pydantic>=2.0.0",
        "grpcio>=1.50.0",
        "grpcio-tools>=1.50.0",
    ],
    python_requires=">=3.9",
)
