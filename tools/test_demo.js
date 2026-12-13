// Exercise the standalone HTML's actual JavaScript, with lightweight DOM stubs.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const html = fs.readFileSync(__dirname+'/../docs/index.html','utf8');
const elements = {};
const document = {getElementById(id){return elements[id]??={value:'',add(){}}}};
const context = vm.createContext({document,Option:function(){}});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],context);
elements.reset.onclick();
assert.match(elements.message.textContent,/85,660/);
elements.loss.value=0;elements.loss.oninput();
assert.match(elements.message.textContent,/162,776/);
elements.market.value='Canada';elements.cap.value=15;elements.market.oninput();
assert.match(elements.message.textContent,/unchanged/);
const calculate=vm.runInContext('(m,c,l)=>compute(data.filter(r=>!m||r.Country===m),c,l)',context);
const rows=JSON.parse(fs.readFileSync(0,'utf8'));
for(const [market,cap,loss,changed,expected] of rows){
 const actual=calculate(market,cap,loss);
 assert.equal(actual.count,changed);
 assert.ok(Math.abs(actual.stress-expected)<0.00001);
}
console.log('PASS | SQL vs HTML JavaScript, '+rows.length+' combinations');
