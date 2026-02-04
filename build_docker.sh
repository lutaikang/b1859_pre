#!/bin/bash
NAMESPACE="${1:-codebase_b1859_app}"
docker build -t "$NAMESPACE" .
