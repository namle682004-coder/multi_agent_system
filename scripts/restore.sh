#!/bin/bash

BACKUP_FILE=$1
QDRANT_API="http://localhost:6333"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup_file.tar.gz>"
    exit 1
fi

echo "Restoring Qdrant from $BACKUP_FILE..."

# Extract backup
TEMP_DIR="/tmp/qdrant_restore_$$"
mkdir -p $TEMP_DIR
tar -xzf $BACKUP_FILE -C $TEMP_DIR

# Restore snapshot
SNAPSHOT_FILE=$(find $TEMP_DIR -name "*.snapshot" | head -1)
if [ -n "$SNAPSHOT_FILE" ]; then
    curl -X PUT "$QDRANT_API/snapshots/restore" -F "snapshot=@$SNAPSHOT_FILE"
    echo "Snapshot restored"
fi

# Cleanup
rm -rf $TEMP_DIR

echo "Restore completed!"