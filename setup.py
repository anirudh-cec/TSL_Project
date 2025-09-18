from setuptools import setup, find_packages
import os

# Read the README file if it exists
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "TSL Project - ServiceNow Document Processing Workflow"

# Read requirements from requirements.txt
def read_requirements():
    requirements_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(requirements_path):
        with open(requirements_path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name="tsl-project",
    version="0.1.0",
    author="TSL Team",
    author_email="team@tsl.com",
    description="A ServiceNow document processing workflow using LangGraph and LangChain",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/tsl-project",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Linguistic",
    ],
    python_requires=">=3.8",
    install_requires=[
        "langgraph>=0.0.40",
        "langchain-openai>=0.0.5",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
        "structlog>=23.0.0",
        "openai>=1.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
            "pre-commit>=3.0.0",
        ],
        "test": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "tsl-workflow=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.txt", "*.md", "*.yml", "*.yaml"],
    },
    keywords=[
        "servicenow",
        "document-processing",
        "langgraph",
        "langchain",
        "workflow",
        "invoice-extraction",
        "ai",
        "nlp",
    ],
    project_urls={
        "Bug Reports": "https://github.com/your-org/tsl-project/issues",
        "Source": "https://github.com/your-org/tsl-project",
        "Documentation": "https://github.com/your-org/tsl-project/blob/main/README.md",
    },
    zip_safe=False,
)
