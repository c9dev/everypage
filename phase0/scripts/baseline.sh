#!/bin/sh
# A: plain auto-tagging. baseline.sh INPUT_DIR OUT_DIR  (needs ACC_CP = Accessure 1.0.2 jar + opendataloader 2.6.0 jar)
java -cp "$ACC_CP" org.opendataloader.pdf.accessure.cli.Main --format tagged-pdf -o "$2" "$1"
