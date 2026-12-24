// Reproducible DOM-stub tests (Node.js; no external packages).
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
const file=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
const elements={};const el=id=>elements[id]||=({value:'',textContent:'',innerHTML:'',disabled:false,add(){},addEventListener(n,fn){this[n]=fn},querySelectorAll(){return []}});
const ctx=vm.createContext({document:{getElementById:el},Option:function(l,v){this.label=l;this.value=v},Date,Map,Set,Math,Number,String,Array,Object,console});
vm.runInContext(file.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const t=id=>el(id).textContent;
assert.equal(t('requests'),'33,970');assert.equal(t('closedRate'),'86.7%');assert.equal(t('median'),'9.0 d');assert.equal(t('within'),'39.9%');
assert.ok(el('action').innerHTML.includes('Overgrown Tree/Branches'));
el('borough').value='3';el('borough').change();assert.equal(t('requests'),'11,855');assert.equal(t('closedRate'),'83.1%');
el('problem').value='7';el('problem').change();assert.equal(t('requests'),'1,135');assert.equal(t('median'),'46.3 d');
el('reset').onclick();assert.equal(t('requests'),'33,970');
el('month').value='6';el('month').change();assert.equal(t('requests'),'13,787');
el('borough').value='5';el('borough').change();el('problem').value='0';el('problem').change(); // unknown borough and animal problem
assert.equal(t('requests'),'0');assert.equal(t('median'),'—');assert.equal(el('export').disabled,true);
el('reset').onclick();assert.equal(t('requests'),'33,970');console.log('PASS: original KPIs, borough and month filters, combined filtering, zero-row behavior, reset, priority insight.');
