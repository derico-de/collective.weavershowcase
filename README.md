# Weaver Showcase

Example add-on: stock Plone changed with plone.weaver patches, next to the same changes with viewlets and template overrides

## Features

- Compatible with Plone 6.2+

## Installation

Add `collective.weavershowcase` to your project's dependencies:

```python
# In your pyproject.toml
dependencies = [
    "collective.weavershowcase",
    # ...
]
```

Then activate the addon in your Plone site's control panel or via GenericSetup.

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/collective/collective.weavershowcase.git
cd collective.weavershowcase

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install in development mode
pip install -e ".[test]"
```

### Running Tests

```bash
pytest
```

### Running Tests with Coverage

```bash
pytest --cov=collective.weavershowcase --cov-report=html
```

## License

GPL-2.0-or-later

## Author

Maik Derstappen <md@derico.de>
