#!/bin/bash
# Download GloVe embeddings script

set -e

EMBEDDINGS_DIR="embeddings"
GLOVE_URL="http://nlp.stanford.edu/data/glove.840B.300d.zip"
GLOVE_FILE="glove.840B.300d.txt"

echo "=================================================="
echo "GloVe Embeddings Download Script"
echo "=================================================="
echo ""
echo "This will download the GloVe 840B 300d embeddings"
echo "File size: ~2.03 GB (compressed), ~5.5 GB (uncompressed)"
echo ""
echo "Press Ctrl+C to cancel, or wait 5 seconds to continue..."
sleep 5

# Create embeddings directory
mkdir -p "$EMBEDDINGS_DIR"
cd "$EMBEDDINGS_DIR"

# Check if already exists
if [ -f "$GLOVE_FILE" ]; then
    echo "✓ GloVe embeddings already exist: $GLOVE_FILE"
    echo "File size: $(du -h $GLOVE_FILE | cut -f1)"
    exit 0
fi

# Download
echo ""
echo "Downloading GloVe embeddings..."
echo "This may take 10-30 minutes depending on your connection..."
curl -o glove.840B.300d.zip "$GLOVE_URL"

# Extract
echo ""
echo "Extracting..."
unzip glove.840B.300d.zip

# Cleanup
rm glove.840B.300d.zip

echo ""
echo "=================================================="
echo "✓ GloVe embeddings downloaded successfully!"
echo "=================================================="
echo "Location: $PWD/$GLOVE_FILE"
echo "File size: $(du -h $GLOVE_FILE | cut -f1)"
echo ""
echo "You can now run the full analysis pipeline."
