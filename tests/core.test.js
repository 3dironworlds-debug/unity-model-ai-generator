const test=require('node:test');const assert=require('node:assert/strict');const catalog=require('../catalog');const C=require('../core');
const v={inputSize:2,hiddenLayers:4,outputSize:1,trainDataSize:1000,learningRate:.1,mutationRate:.1};
test('16 unique bilingual templates and class filenames',()=>{assert.equal(catalog.length,16);assert.equal(new Set(catalog.map(x=>x.id)).size,16);for(const m of catalog){assert.ok(m.en&&m.fa&&m.reqEn&&m.reqFa);assert.equal(C.validate(m.id,v,'custom request',['model']),m);for(const lang of ['en','fa'])assert.ok(C.prompt(m,v,'custom request','model',lang).includes(m.cls+'.cs'));}});
test('all four output roles have distinct filenames',()=>{for(const m of catalog)assert.equal(new Set(Object.keys(C.roles).map(r=>C.filename(m,r))).size,4)});
test('invalid selection, empty custom and no outputs rejected',()=>{assert.throws(()=>C.validate('',v,'',['model']),/select/);assert.throws(()=>C.validate('custom',v,' ',['model']),/custom/);assert.throws(()=>C.validate('astar',v,'',[]),/outputs/)});
test('invalid numbers and nondivisible transformer width rejected',()=>{assert.throws(()=>C.validate('perceptron',{...v,inputSize:''},'',['model']),/numeric/);assert.throws(()=>C.validate('perceptron',{...v,inputSize:1.5},'',['model']),/numeric/);assert.throws(()=>C.validate('transformer',{...v,hiddenLayers:5},'',['model']),/embedding/)});
test('A* ignores irrelevant numeric inputs',()=>assert.ok(C.validate('astar',{},'',['model'])));
test('perceptron no XOR training claim',()=>assert.match(C.prompt(catalog[0],v,'','model','en'),/not XOR/));
test('dependent prompt includes prior source and exact filename',()=>{const p=C.prompt(catalog[0],v,'','example','en','public class Perceptron {}');assert.match(p,/ExampleUsage.cs/);assert.match(p,/public class Perceptron/)});
test('endpoints validated',()=>{assert.equal(C.endpoint('http://127.0.0.1:8080/v1/chat/completions'),'http://127.0.0.1:8080/v1/chat/completions');for(const x of ['file:///chat/completions','http://u:p@localhost/chat/completions','https://example.com/other'])assert.throws(()=>C.endpoint(x),/endpoint/)});
test('extract raw and fenced source, reject malformed responses',()=>{assert.equal(C.extract('```csharp\npublic class A {}\n```'),'public class A {}\n');assert.equal(C.extract('class A {}'),'class A {}\n');assert.throws(()=>C.extract(''),/empty/);assert.throws(()=>C.extract('Here is some advice'),/format/);assert.throws(()=>C.extract('```csharp\nclass A {}\n```\nMore'),/format/)});
test('ZIP signatures, count, UTF-8 filenames and CRC',()=>{const z=C.zip([{name:'A.cs',content:'class A {}'},{name:'B.cs',content:'// فارسی'}]);const d=new DataView(z.buffer);assert.equal(d.getUint32(0,true),0x04034b50);assert.equal(d.getUint32(z.length-22,true),0x06054b50);assert.equal(d.getUint16(z.length-12,true),2);assert.equal(d.getUint32(d.getUint32(z.length-6,true),true),0x02014b50)});

test('non-loopback HTTP endpoints rejected; trusted HTTPS and loopback accepted',()=>{
 for(const url of ['http://192.168.1.10:8080/v1/chat/completions','http://example.org/v1/chat/completions','http://localhost.example.org/chat/completions'])assert.throws(()=>C.endpoint(url),/secureEndpoint/);
 for(const url of ['http://localhost:8080/chat/completions','http://[::1]:8080/v1/chat/completions'])assert.ok(C.isLoopback(C.endpoint(url)));
 assert.equal(C.isLoopback(C.endpoint('https://example.org/v1/chat/completions')),false);
});
test('expected C# type must match the generated filename heuristic',()=>{
 assert.equal(C.extract('public partial class Perceptron {}','Perceptron'),'public partial class Perceptron {}\n');
 assert.equal(C.extract('public record struct Trainer {}','Trainer'),'public record struct Trainer {}\n');
 assert.throws(()=>C.extract('public class WrongName {}','Perceptron'),/classMismatch/);
});
test('both language dictionaries include every static UI key and security message',()=>{
 const fs=require('node:fs');const vm=require('node:vm');const path=require('node:path');
 const js=fs.readFileSync(path.join(__dirname,'..','app.js'),'utf8');
 const start=js.indexOf('const dict=');const end=js.indexOf('\nlet lang=',start);
 const context={};vm.runInNewContext(js.slice(start,end)+';this.translations=dict;',context);
 const {en,fa}=context.translations;
 assert.deepEqual(Object.keys(en).sort(),Object.keys(fa).sort());
 const html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
 for(const m of html.matchAll(/data-(?:t|placeholder)="([^"]+)"/g)){assert.ok(en[m[1]],m[1]);assert.ok(fa[m[1]],m[1]);}
 for(const k of ['secureEndpoint','classMismatch','slogan','http','timeout'])assert.ok(en[k]&&fa[k],k);
});
