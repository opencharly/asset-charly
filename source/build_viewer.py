#!/usr/bin/env python3
"""Writes viewer/index.html: page.html with the shots and marks of both sets inside.   python3 build_viewer.py out.html"""
import json, sys
load = lambda f: json.dumps(json.load(open(f)), separators=(',', ':')); s = open('page.html').read()
open(sys.argv[1], 'w').write(s.replace('/*SHOTS*/', load('shots.json')).replace('/*ROOMS*/', load('rooms.json')))
