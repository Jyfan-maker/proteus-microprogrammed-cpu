"""Python 3.10+; rebuild from the supplied SUB table, assemble with ASEM-51."""
from pathlib import Path
import re,subprocess,tempfile,shutil,os
D=Path(__file__).resolve().parent
I=D/'INSTRUCTIONS'
P=D/'PROGRAMS'
# Honor an explicit ASEM path, then search the usual Proteus installations.
def assembler():
    if os.environ.get("ASEM"):
        return Path(os.environ["ASEM"]).resolve()
    candidates = [Path(drive + ":/Program Files (x86)/Labcenter Electronics/Proteus 8 Professional/Tools/ASEM51/ASEM.EXE") for drive in "CD"]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError("Set ASEM to the full path of ASEM.EXE")
asm=assembler()
src=next(D.parent.glob('基于Proteus*/排序微指令集.txt'),D/'base.txt')
def table(src):
    m={}
    for l in src.read_text(encoding='gbk').splitlines():
        a=re.search(r'\[([01]{5})\]',l)
        if a:
            bits=''.join(l.split())[:24]
            m[int(a[1],2)]=bytes(int(bits[j:j+8],2) for j in (0,8,16))
    assert sorted(m)==list(range(32))
    return m
m=table(src)
assert m[20].hex()=='003240'
# I4 feeds CN. CMP needs I4=0 like SUB. TEST uses logic mode.
# P3 disabled: both new instructions take a register only.
for addr,word in {7:'b81c13',10:'601c13',19:'005c10',16:'003040'}.items():
    m[addr]=bytes.fromhex(word)
labels='FETCH JMP SOP SET IN OUT MOV TEST LAD STO CMP XOR SUB ADD AND OR FLAGS STORE IMM OPERAND WRITE FETCH2 STO1 PUSH ALUI ALUR LAD1 POP DATA LOAD JMP1 JMP2'.split()
def readhex(p):
    data=bytearray()
    for l in p.read_text().splitlines():
        b=bytes.fromhex(l[1:])
        assert l.startswith(':') and sum(b)%256==0 and len(b)==b[0]+5
        if b[3]==1: return bytes(data)
        assert b[3]==0 and int.from_bytes(b[1:3],'big')==len(data)
        data.extend(b[4:-1])
    raise ValueError('no EOF')
def emit(folder,name,code,notes):
    lines=['ORG 0000H']+[f' DB {v:08b}B ; {i:02X} {notes.get(i,"")}' for i,v in enumerate(code)]+['END']
    source=folder/(name+'.ASM')
    source.write_text('\n'.join(line.rstrip() for line in lines)+'\n',encoding='ascii')
    with tempfile.TemporaryDirectory() as td:
        shutil.copyfile(source,Path(td)/'T.ASM')
        r=subprocess.run([str(asm),'T.ASM','T.HEX','T.LST'],cwd=td,capture_output=True)
        if r.returncode: raise RuntimeError(r.stdout+r.stderr)
        assert readhex(Path(td)/'T.HEX')==bytes(code)
        shutil.copyfile(Path(td)/'T.HEX',folder/(name+'.HEX'))
for k in range(3):
    emit(I,'EPROM'+str(k+1),[m[i][k] for i in range(32)],dict(enumerate(labels)))
(D/'control.tsv').write_text('uAddr\tEPROM1\tEPROM2\tEPROM3\tStep\n'+''.join(f'{i:02X}\t'+'\t'.join(f'{v:08b}' for v in m[i])+'\t'+labels[i]+'\n' for i in range(32)),encoding='ascii')
# default: TEST zero, TEST sign, CMP negative, CMP equal, SUB, ADD, AND, OR, XOR
code=[]; notes={}; fix=[]; marks={}
def op(text,*bs):
    notes[len(code)]=text
    code.extend(bs)
def branch(b,target):
    op({16:'JMP',0x18:'JZ',28:'JS'}[b]+' '+target,b,0)
    fix.append((len(code)-1,target))
def pair(a,b):
    op(f'SET R0,{a:02X}H',0x30,a);op(f'SET R1,{b:02X}H',0x34,b)
def check(instr,byte,jump,n):
    op(f'{instr} R0,R{byte & 3}',byte);branch(jump,'ok'+str(n))
    op(f'SET R2,{0xe0+n:02X}H',0x38,0xe0+n);op('OUT R2,P0',0x58);op('HLT',1)
    marks['ok'+str(n)]=len(code)
pair(0xf0,0x0f);check('TEST',0x71,0x18,1)
# Verify in place after observing the inputs. Both registers are reloaded before reuse.
def verify(reg,value,n):
    if n==2: op('OUT R0,P0',0x50)
    op(f'SUBI R{reg},{value:02X}H',0xc0+4*reg,value);branch(0x18,'ok'+str(n))
    op(f'SET R2,{0xe0+n:02X}H',0x38,0xe0+n);op('OUT R2,P0',0x58);op('HLT',1)
    marks['ok'+str(n)]=len(code)
verify(0,0xf0,2);verify(1,0x0f,3)
pair(0x81,0x80);check('TEST',0x71,28,4)
pair(3,4);check('CMP',0xa1,28,5);verify(0,3,6)
op('SET R0,04H',0x30,4)  # R1 is still 04H
check('CMP',0xa1,0x18,7)
op('SET R1,03H',0x34,3)  # CMP preserved R0=04H
for j,(ins,b,value) in enumerate([('SUB',193,1),('ADD',209,4),('AND',225,0),('OR',241,3),('XOR',177,0)]):
    op(ins+' R0,R1',b);op('OUT R0,P0',80)
    op('SET R3,expected',60,value)
    check('CMP',0xa3,0x18,8+j)
op('SET R2,pass',56,0xa5);op('OUT R2,P0',88);op('HLT',1)
for loc,target in fix:code[loc]=marks[target]
assert len(code)<=128, 'AR7 selects RAM above 7FH'
emit(P,'JS',code,notes)
debug=D/'80C51'/'Debug'
debug.mkdir(parents=True,exist_ok=True)
subprocess.run([str(asm),str(Path('..','..','PROGRAMS','JS.ASM')),'Debug.HEX','Debug.lst'],cwd=debug,check=True)
assert (debug/'Debug.HEX').read_bytes()==(P/'JS.HEX').read_bytes()
ddx=asm.with_name('ASEMDDX.EXE')
if ddx.exists():
    subprocess.run([str(ddx),'Debug.lst'],cwd=debug,check=True)
for name,a,b,c,j in [('TEST_Z',240,15,0x71,0x18),('TEST_NZ',240,128,0x71,0x18),('CMP_LT',3,4,0xa1,28),('CMP_GT',4,3,0xa1,28),('CMP_EQ',4,4,0xa1,0x18)]:
    emit(P,name,[48,a,52,b,c,j,11,56,17,88,1,56,34,88,1],
         {0:'SET R0',2:'SET R1',4:'TEST R0,R1' if c==0x71 else 'CMP R0,R1',5:'JZ 0BH' if j==0x18 else 'JS 0BH',7:'SET R2,11H',9:'OUT R2,P0',10:'HLT',11:'SET R2,22H',13:'OUT R2,P0',14:'HLT'})
# Temporary breakpoint copies each overwrite one byte without shifting jump targets.
bp=P/'breakpoints'
bp.mkdir(exist_ok=True)
for at in (0x04,0x05,0x0b,0x2c):
    probe=code.copy()
    probe[at]=1
    emit(bp,f'JS_{at:02X}',probe,{**notes,at:'HLT (probe only)'})
print('ASEM-51 OK: 3 ROMs, 6 programs. JS length',len(code))
