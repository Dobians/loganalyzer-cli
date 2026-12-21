#!/usr/bin/env bash
set -e
python main.py --help
python main.py -i data/server.log --mode process --level ERROR
python main.py -i data/server.log --mode analyze
python main.py -i data/server.log --mode stats -v
