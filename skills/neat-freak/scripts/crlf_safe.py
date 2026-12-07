#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CRLF-SAFE repair applier (Pattern SS / HHHH hardening).

Works on BYTES: detects the dominant line terminator of the original file and
re-applies edits while preserving it exactly. No LF<->CRLF conversion.
"""
import os, re, json, shutil, sys

VAULT = "/home/pigo/Documents/Pigo_Obsidian"
BACKUP = "/tmp/defrag_20261206/backup"

def read_bytes(p):
    with open(p, "rb") as fh:
        return fh.read()

def write_bytes(p, data):
    with open(p, "wb") as fh:
        fh.write(data)

def dominant_eol(b):
    crlf = b.count(b"\r\n")
    lf = b.count(b"\n") - crlf
    return b"\r\n" if crlf >= lf else b"\n"

def backup(p, rel):
    bp = os.path.join(BACKUP, rel)
    os.makedirs(os.path.dirname(bp), exist_ok=True)
    if not os.path.exists(bp):
        shutil.copy2(p, bp)

def apply_text_edits(rel, edits):
    """edits: list of (old_str, new_str) applied as literal byte replacements."""
    p = os.path.join(VAULT, rel)
    orig = read_bytes(p)
    eol = dominant_eol(orig)
    data = orig
    total = 0
    for old, new in edits:
        ob = old.replace("\n", eol.decode()).encode("utf-8")
        nb = new.replace("\n", eol.decode()).encode("utf-8")
        n = data.count(ob)
        if n == 0:
            # try LF-normalised form
            ob2 = old.encode("utf-8"); nb2 = new.encode("utf-8")
            n = data.count(ob2)
            if n:
                data = data.replace(ob2, nb2); total += n; continue
            continue
        data = data.replace(ob, nb)
        total += n
    if data != orig:
        backup(p, rel)
        write_bytes(p, data)
    return {"file": rel, "replacements": total, "eol": "CRLF" if eol == b"\r\n" else "LF",
            "changed": data != orig}
