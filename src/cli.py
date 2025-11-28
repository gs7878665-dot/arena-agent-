import argparse
from pathlib import Path

def build_cli():
    parser = argparse.ArgumentParser("ARENA Orchestrator")
    parser.add_argument("--topic-file", type=str, required=True, help="Path to topic JSON file in examples/")
    parser.add_argument("--out-dir", type=str, default="outputs", help="Output base directory")
    parser.add_argument("--mode", type=str, choices=["canned","live"], default=None, help="Override mode in config")
    return parser

def parse_args():
    parser = build_cli()
    return parser.parse_args()
