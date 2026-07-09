#!/bin/bash
echo " BESHOY MAGDY AI Terminal v2.0"
echo " ─────────────────────────────"
pip install PyQt5 requests --quiet 2>/dev/null || pip3 install PyQt5 requests --quiet 2>/dev/null
python3 main.py
