import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent


def shift():
    return json.loads((ROOT / 'samples' / 'shift.json').read_text(encoding='utf-8'))


def offsite(card, queries):
    program = 'import sys; sys.path.insert(0,sys.argv[1]); from board.field_query import main; main()'
    with TemporaryDirectory() as empty:
        process = subprocess.run([sys.executable, '-I', '-B', '-c', program, str(ROOT)],
                                 cwd=empty, input=json.dumps({'card': card.hex(), 'queries': queries}),
                                 capture_output=True, text=True, timeout=45, check=True)
    return json.loads(process.stdout)
