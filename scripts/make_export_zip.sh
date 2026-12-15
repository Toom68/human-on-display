#!/bin/bash
# Final export: everything a builder needs, zipped into project folder.
set -e
REPO=/home/thomas/orca/workspaces/humanondisplay/Orchestrator
cd "$REPO"
OUT="human-on-display_export_$(date +%Y%m%d).zip"
rm -rf /tmp/hod_export && mkdir -p /tmp/hod_export/human-on-display
for d in cad firmware simulator print study-piece docs renders research assets concepts booklet; do
  [ -d "$REPO/$d" ] && cp -r "$REPO/$d" /tmp/hod_export/human-on-display/ 2>/dev/null
done
for f in PRINTING.md REVIEW_R1.md REVIEW_R2.md REVIEW_R3.md AGENTS.md; do
  [ -f "$REPO/$f" ] && cp "$REPO/$f" /tmp/hod_export/human-on-display/
done
find /tmp/hod_export -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null
find /tmp/hod_export -name "*.pyc" -delete 2>/dev/null
cd /tmp/hod_export
zip -qr "$REPO/$OUT" human-on-display
echo "ZIP: $OUT ($(du -h "$REPO/$OUT" | cut -f1))"
