"""Negative controls on temporary in-memory ROM copies only."""
import check as c
import tempfile
from pathlib import Path
from shutil import copytree
original=c.rom[:]
with tempfile.TemporaryDirectory() as t:
    copytree(c.D/'PROGRAMS',Path(t)/'PROGRAMS')
    c.D=Path(t)
    for addr,word,error in [(7,'e81c13',0xe1),(16,'003240',0xe2),(10,'901c13',0xe5),(20,'003040',0xe8)]:
        c.rom[:]=original
        c.rom[addr]=tuple(bytes.fromhex(word))
        try:c.run('JS',[165])
        except AssertionError as exc:
            outputs=exc.args[0][1]
            assert outputs[-1]==error,outputs
            print('mutation',hex(addr),word,'detected',hex(error))
        else:raise AssertionError('missed error')

