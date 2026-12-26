const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const html = fs.readFileSync(process.argv[2] || path.join(__dirname, '../assets/preset-preview.html'), 'utf8');
const elements = {};
const defaults = {preset:'plain',command:'pipeline',state:'changed',mode:'default',width:'80'};
function element(id) {
  return elements[id] ||= {
    value: defaults[id] || '', checked:false,
    type:['ascii','nocolor'].includes(id)?'checkbox':'select',
    innerHTML:'', textContent:'', addEventListener(){},
  };
}
const context = vm.createContext({document:{getElementById:element},navigator:{}});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
let cases = 0;
for(const preset of ['plain','bar']) for(const command of ['action','status','pipeline','tests'])
for(const state of ['changed','noop','warning','failure','long'])
for(const mode of ['default','verbose','quiet','json']) for(const width of [20,50,80,120])
for(const ascii of [false,true]) for(const nocolor of [false,true]) {
  for(const [id,value] of Object.entries({preset,command,state,mode,width})) element(id).value=String(value);
  element('ascii').checked=ascii;element('nocolor').checked=nocolor;
  vm.runInContext('render()',context);
  const out=element('output');
  if(mode==='json') {
    const data=JSON.parse(out.textContent);
    assert.equal(data.command,command);
    assert.equal(data.rows.length,state==='noop'?0:3);
  } else {
    const plain=out.innerHTML.replace(/<[^>]+>/g,'').replaceAll('&gt;','>').replaceAll('&lt;','<').replaceAll('&amp;','&');
    const silent=mode==='quiet'&&!['status','tests'].includes(command)&&!['warning','failure'].includes(state);
    assert.equal(plain.trim().length===0,silent);
    assert(!plain.includes('\n\n\n'));
    const copy=vm.runInContext('copyOutput',context);
    if(['warning','failure'].includes(state))assert(copy.includes('demo inputs restore'));
    if(mode==='verbose'&&command!=='tests'&&state==='long')assert(copy.includes('data/climate/regional/precipitation/ensemble-2050-2080.nc'));
    if(command==='tests'&&mode==='verbose'&&state==='failure'&&width>=50)assert(/^ {8}observed  /m.test(plain));
    assert(plain.split('\n').every(s=>s.length<=Math.min(width,92)),JSON.stringify({preset,command,state,mode,width,ascii,plain}));
    if(ascii)assert(!/[^\x00-\x7f]/.test(plain));
    if(nocolor)assert(!/class="(?:blue|cyan|green|yellow|red|dim)"/.test(out.innerHTML));
    if(!nocolor&&mode==='verbose'&&state!=='noop'){
      assert(out.innerHTML.includes('class="blue"'));
      assert(out.innerHTML.includes('class="dim"'));
    }
    if(!nocolor&&command==='status'&&state!=='noop'&&mode!=='quiet'&&width>=50){
      assert(/class="dim">configuration\s*<\/span>/.test(out.innerHTML));
      assert(!/class="blue">configuration\s*<\/span>/.test(out.innerHTML));
    }
    if(['warning','failure'].includes(state))assert(plain.replace(/\s+/g,'').includes('demoinputsrestore'));
    if(mode==='quiet'||state==='noop')assert(!plain.includes('Demo '));
    if(mode==='verbose'&&state!=='noop')assert(plain.includes(command==='tests'?'observed':'source'));
    if(preset==='bar'&&command==='pipeline'&&mode==='default'&&state!=='noop')assert(plain.includes('PREPARE'));
  }
  cases++;
}
console.log(`PASS: ${cases} renderer combinations; widths, ASCII, color, JSON, fixes, and modes.`);
