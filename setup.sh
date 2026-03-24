#!/usr/bin/env bash

python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Environment ready. Run:"
echo "python redscope.py -u https://example.com"
