"""Scope: ROM control paths for ALU, ISA model for SET/MOV/JMP/OUT/HLT. No circuit timing."""
from pathlib import Path
import csv
D=Path(__file__).resolve().parent
def read(p):
    data=[]
    for line in p.read_text().splitlines():
        b=bytes.fromhex(line[1:])
        assert sum(b)%256==0 and len(b)==b[0]+5
        if b[3]==1:return data
        assert b[3]==0 and len(data)==int.from_bytes(b[1:3],'big')
        data.extend(b[4:-1])
    raise ValueError('missing EOF')
rom=list(zip(*(read(D/'INSTRUCTIONS'/f'EPROM{i}.HEX') for i in (1,2,3)),strict=True))
assert len(rom)==32
def alu(ir,x,y,r):
    u=ir>>4; path=[];a=b=f=None
    for step in range(6):
        path.append(u)
        s,t,n=rom[u]
        if s:f=s
        if t==0x1c:a=x
        elif t==0x5c:assert r; b=y
        elif t==0x48:assert not r
        elif t==0xac:assert not r;b=y
        elif t in (0x30,0x32):
            assert n==64
            # U38 latches CN from IR4 in the dual-operand arithmetic path.
            cn=(ir>>4)&1
            if f==0x60:v=a-b-cn
            elif f==0xb8:v=a&b
            elif f==0x90:v=a+b+1-cn
            elif f==0x68:v=a^b
            elif f==0xe8:v=a|b
            else:raise ValueError(f)
            v &=255
            return (v if t&2 else x),v==0,v>=128,path
        else:raise ValueError((u,t))
        u=(n&31)|int(bool(n&32 and r))
    raise ValueError('loop')
def run(name,expected):
    p=read(D/'PROGRAMS'/(name+'.HEX'))
    assert len(p)<=128, name
    reg=[0]*4;pc=0;z=s=False;out=[]
    with (D/(name+'.csv')).open('w',newline='') as h:
        w=csv.writer(h);w.writerow('PC IR uALU R0 R1 R2 R3 Z S P0 nextPC'.split())
        for _ in range(256):
            old=pc;i=p[pc];pc+=1
            op=i>>4;a=(i>>2)&3;b=i&3;path=[]
            if i==1:pass
            elif op==3:reg[a]=p[pc];pc+=1
            elif op==6:reg[a]=reg[b]
            elif op==5:out.append(reg[a])
            elif i in [16,0x18,28]:pc=p[pc] if {16:True,0x18:z,28:s}[i] else pc+1
            elif op in [7,10,11,12,13,14,15]:
                assert b or op not in (7,10)
                y=reg[b] if b else p[pc];pc+=int(not b)
                reg[a],z,s,path=alu(i,reg[a],y,b)
            else:raise ValueError(i)
            w.writerow([f'{old:02X}',f'{i:02X}','-'.join(f'{u:02X}' for u in path),*[f'{v:02X}' for v in reg],int(z),int(s),f'{out[-1]:02X}' if out else '',f'{pc:02X}'])
            if i==1:break
        else:raise ValueError('no HLT')
    assert out==expected,(name,out)
    if name!='JS':
        assert reg[:2]==[p[1],p[3]] and p[5] in (0x18,0x1c)
        assert old==(0x0e if expected==[0x22] else 0x0a)
    else:
        assert old==0x7f and pc==0x80
    print(name,'PASS','P0',bytes(out).hex(' ').upper())
for name,v in [('TEST_Z',34),('TEST_NZ',17),('CMP_GT',17),('CMP_LT',34),('CMP_EQ',34)]:run(name,[v])
run('JS',[240,1,4,0,3,0,165])
for op in [7,10]:
    for x in range(256):
        for y in range(256):
            e=(x-y)%256 if op==10 else x&y
            assert alu(op*16+1,x,y,1)==(x,e==0,bool(e&128),[op,19,16])
print('CMP + TEST: 131072 byte pairs PASS')
for x in range(256):
    for y in [0,1,127,128,255]:
        for op,e in enumerate([x^y,x-y,x+y,x&y,x|y],11):
            for b in (0,1):
                assert alu(op*16+b,x,y,b)[:3]==(e%256,e%256==0,bool(e&128))
print('ALU regression: 12800 register/immediate cases PASS')


js=read(D/'PROGRAMS'/'JS.HEX')
for at in (0x04,0x05,0x0b,0x2c):
    probe=read(D/'PROGRAMS'/'breakpoints'/f'JS_{at:02X}.HEX')
    assert probe==js[:at]+[1]+js[at+1:]
print('4 breakpoint images: one HLT substitution each PASS')
