# setup.py
from setuptools import setup, find_packages
import os

# Read README for long description
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="minhde_django_admin_auto",
    version="1.0.0",
    author="Huỳnh Nhị Đệ",
    author_email="de.huynh@minhde.com",
    description="Drop-in auto admin generator for Django projects with metadata configuration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/minhdegiaiphapso/minhde_django_admin_auto",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        'minhde_django_admin_auto': [
            'static/minhde_django_admin_auto/css/*',
            'templates/minhde_django_admin_auto/**/*.html',
            'metadata/examples/*.json',
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Web Environment",
        "Framework :: Django",
        "Framework :: Django :: 3.2",
        "Framework :: Django :: 4.0",
        "Framework :: Django :: 4.1",
        "Framework :: Django :: 4.2",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    keywords="django, admin, auto-generator, metadata, configuration, minhde",
    project_urls={
        "Bug Reports": "https://github.com/minhdegiaiphapso/minhde_django_admin_auto/issues",
        "Source": "https://github.com/minhdegiaiphapso/minhde_django_admin_auto",
        "Documentation": "https://github.com/minhdegiaiphapso/minhde_django_admin_auto/wiki",
    },
)