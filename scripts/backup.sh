#!/bin/bash

# Qdrant backup script to S3/Azure

BACKUP_DIR="/tmp/qdrant_backup_$(date +%Y%m%d_%H%M%S)"
S3_BUCKET="${BACKUP_S3_BUCKET:-qdrant-backups}"
QDRANT_DATA="/var/lib/qdrant/snapshots"

echo "Starting Qdrant backup..."

# Create backup directory
mkdir -p $BACKUP_DIR

# Create snapshot via Qdrant API
curl -X POST "http://localhost:6333/snapshots" -o "$BACKUP_DIR/snapshot.snapshot"

# Backup config
cp /etc/qdrant/config.yaml "$BACKUP_DIR/"

# Compress
tar -czf "$BACKUP_DIR.tar.gz" -C /tmp $(basename $BACKUP_DIR)

# Upload to S3 (if configured)
if command -v aws &> /dev/null; then
    aws s3 cp "$BACKUP_DIR.tar.gz" "s3://$S3_BUCKET/qdrant_backup_$(date +%Y%m%d_%H%M%S).tar.gz"
    echo "Uploaded to S3: s3://$S3_BUCKET"
fi

# Upload to Azure Blob (if configured)
if command -v az &> /dev/null && [ -n "$BACKUP_AZURE_CONTAINER" ]; then
    az storage blob upload --container-name $BACKUP_AZURE_CONTAINER --file "$BACKUP_DIR.tar.gz" --name "qdrant_backup_$(date +%Y%m%d_%H%M%S).tar.gz"
    echo "Uploaded to Azure"
fi

# Cleanup
rm -rf $BACKUP_DIR $BACKUP_DIR.tar.gz

echo "Backup completed!"