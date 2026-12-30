"""Writes every document. Usage: python3 gen/build.py [module ...]"""
import importlib
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MODS = ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4"]
for m in sys.argv[1:] or MODS:
    for doc in importlib.import_module(m).DOCS:
        c = doc.write()
        print(doc.nn, doc.slug, len(doc.pages), "sections", c, "total", sum(c.values()))
