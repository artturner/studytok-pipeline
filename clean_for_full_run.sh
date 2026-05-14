#!/bin/bash
# Clean all generated data for fresh full run
rm -rf data/stage1_output/*
rm -rf data/stage2_output/*
rm -rf data/stage3_output/*
rm -rf data/stage4_output/*
rm -rf data/cache/*
rm -f data/.processed_chunks.json
rm -f .checkpoint.json
echo "✓ All data cleaned. Ready for full dataset run."
