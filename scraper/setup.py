from setuptools import setup, find_packages

setup(
    name="project",
    version="1.0",
    packages=find_packages(include=["scraper*", "config*", "db*", "db.models","enums","helpers","*postprocessors"]),
    package_data={
        "": [".env"],  # Include the `.env` file
        "db": ["*.pem"],  # Include `.pem` files
    },
    include_package_data=True,
    entry_points={"scrapy": ["settings = scraper.settings"]},
)
