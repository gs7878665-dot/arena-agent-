#!/usr/bin/env bash
set -e
TOPIC_DIR=${1:-examples}
for f in ${TOPIC_DIR}/topic_*.json; do
  echo "Running topic: $f"
  python src/orchestrator.py --topic-file "$f"
done
