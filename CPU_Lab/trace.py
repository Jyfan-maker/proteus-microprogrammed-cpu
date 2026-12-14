import csv,json
from pathlib import Path
d=Path(__file__).resolve().parent
data={p.stem:list(csv.DictReader(p.open())) for p in sorted(d.glob('*.csv'))}
rom={r['uAddr']:r for r in csv.DictReader((d/'control.tsv').open(),delimiter='\t')}
html="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>模型机指令回放</title>
<style>body{margin:auto;max-width:930px;padding:5vw;background:#f5f6f2;color:#173244;font:16px/1.6 system-ui}small{color:#387367}h1{margin:6px 0}section{background:white;padding:22px;border:1px solid #d6dfdb;border-radius:12px;margin:16px 0}button,select{padding:9px 15px;background:#174957;color:white;border:0;border-radius:6px;font:inherit;cursor:pointer}button:disabled{opacity:.45}input{width:100%;accent-color:#087f73}#regs{display:flex;flex-wrap:wrap;gap:14px}b{display:block;font: bold 24px monospace}article{padding:10px;min-width:65px;background:#f0f5f6;border-radius:6px}.new{background:#c2efdb}pre{overflow:auto;line-height:2}mark{background:#c2efdb}#desc{min-height:48px}</style>
<small>8 位模型计算机　/　软件模型轨迹 · 十六进制</small><h1>一条指令改变了什么？</h1>
<select id="sel"></select> <button id="prev">上一步</button> <button id="next">下一步</button> <span id="pos"></span>
<input id="bar" type="range" min="0" value="0">
<section><h2 id="inst"></h2><div id="regs"></div><p id="desc"></p><small>绿色表示相对上一步发生变化。寄存器显示执行后的值，PC 显示本次取指位置。</small></section>
<section><strong>执行阶段的微地址与控制字</strong><pre id="words"></pre><small>公共取指路径为 00 → 15。此处仅读取 ALU 路径的控制字，其余指令按语义回放。画面不代表 Proteus 电路实测。</small></section>
<script>const data=DATA,rom=ROM,el=id=>document.getElementById(id),s=el('sel'),bar=el('bar');
for(let k in data)s.add(new Option(k,k));s.value='JS';
function render(){
let rows=data[s.value];bar.max=rows.length-1;let i=+bar.value,r=rows[i],p=rows[i-1]||{},v=parseInt(r.IR,16),a=v>>2&3,b=v&3,o=v>>4;
let name=({1:'HLT',24:'JZ',28:'JS'})[v]||({3:'SET',5:'OUT',6:'MOV',7:'TEST',10:'CMP',11:'XOR',12:b?'SUB':'SUBI',13:'ADD',14:'AND',15:'OR'})[o];
el('prev').disabled=i===0;el('next').disabled=i===rows.length-1;el('pos').textContent=(i+1)+' / '+rows.length;
el('inst').textContent='PC '+r.PC+'　'+r.IR+'　'+name+(o>=3?' R'+a+(o>=6&&b?', R'+b:''):'');
el('regs').innerHTML=['R0','R1','R2','R3','Z','S','P0'].map(k=>'<article class="'+(i&&p[k]!==r[k]?'new':'')+'">'+k+'<b>'+(r[k]||'—')+'</b></article>').join('');
el('desc').textContent=({TEST:'按位与只更新标志，两个寄存器均保留。',CMP:'做减法并保留操作数，比较结果只反映在标志中。',JZ:'检查 ZF 是否为 1。',JS:'检查 SF 是否为 1。',OUT:'将寄存器内容送往端口 0。',HLT:'停机。最终端口值为 '+r.P0+'H。',SET:'把后续字节装入目的寄存器。',MOV:'复制源寄存器。'})[name]||'运算结果写回目的寄存器。';
if(v!==1)el('desc').textContent+=' 下一次取指地址为 '+r.nextPC+'H。';
el('words').textContent=r.uALU?r.uALU.split('-').map(k=>[k,rom[k].EPROM1,rom[k].EPROM2,rom[k].EPROM3,rom[k].Step].join('   ')).join('\\n'):'本步按指令语义模拟。'}
s.onchange=()=>{bar.value=0;render()};bar.oninput=render;el('prev').onclick=()=>{bar.stepDown();render()};el('next').onclick=()=>{bar.stepUp();render()};render()</script></html>"""
(d/'trace.html').write_text(html.replace('DATA',json.dumps(data),1).replace('rom=ROM,','rom='+json.dumps(rom)+','),encoding='utf8')
