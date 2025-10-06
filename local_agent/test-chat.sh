#!/bin/bash

# Test script to demonstrate the continuous chat flow

echo "=== Testing Doc-Agent CLI ==="
echo ""
echo "This will demonstrate the continuous chat loop."
echo "The agent will keep running until you press Ctrl+C twice."
echo ""
echo "Starting in 3 seconds..."
sleep 3

cd /e/Code/Doc-Agent/local_agent
cargo run
