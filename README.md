# RedScope

RedScope is a passive CLI tool for QA/AppSec designed to analyze frontend applications and detect potential security issues.

## Features

- Extract endpoints from JavaScript bundles
- Analyze security headers (HSTS, CSP, etc.)
- Detect exposed secrets (API keys, tokens, JWT)
- Analyze JavaScript files from:
  - Live URL
  - HAR files
  - Local JS directory

## Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

## Usage

### 🔹 URL mode (live analysis)
```bash
python redscope.py -u https://example.com
