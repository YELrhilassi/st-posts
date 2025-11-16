#!/bin/bash
source $(dirname "$0")/cli/.venv/bin/activate
python -m cli.main "$@"
