"""make.py <who> <outdir> [preview prefix | -]: sculpts one fighter and writes <outdir>/<who>.glb"""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(__file__))
who, out = sys.argv[1], sys.argv[2]; prev = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
t = time.time(); importlib.import_module(who).build(f'{out}/{who}.glb', prev); print('built', who, round(time.time() - t), 's')
