# SPDX-License-Identifier: GPL-3.0-or-later
"""folders.py - where the games are: folders.txt, one NAME=folder a line."""
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'folders.txt'), encoding='utf-8') as f:
    FOLDERS = dict(line.strip().split('=', 1) for line in f if '=' in line)
COD4, WAW, FFMPEG = FOLDERS['COD4'], FOLDERS['WAW'], FOLDERS['FFMPEG']
