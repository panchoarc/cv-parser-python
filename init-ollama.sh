#!/bin/bash
set -e

echo "🚀 Starting Ollama..."

ollama serve &

until (echo > /dev/tcp/localhost/11434) >/dev/null 2>&1; do
  echo "⏳ Waiting for Ollama..."
  sleep 2
done

echo "✅ Ollama is ready"

: "${OLLAMA_MODEL:?OLLAMA_MODEL is required}"

if ! ollama list | grep -q "$OLLAMA_MODEL"; then
  echo "📥 Pulling model: $OLLAMA_MODEL"
  ollama pull "$OLLAMA_MODEL"
else
  echo "✔ Model already exists"
fi

echo "🔥 Ready"
wait