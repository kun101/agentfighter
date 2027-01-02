// removes top-level functions, consts and fighter draw methods that nothing reaches any more
const acorn=require('/opt/node-tools/node_modules/acorn'),fs=require('fs'),R='/home/user/agentfighter/';const dry=process.argv[2]==='dry';
const all=fs.readdirSync(R+'js').filter(f=>f.endsWith('.js')&&!/three3d|voice|fonts/.test(f));const s3=fs.readdirSync(R+'src3d').filter(f=>f.endsWith('.js')).map(f=>fs.readFileSync(R+'src3d/'+f,'utf8')).join('\n'),tests=fs.readdirSync(R+'tests').map(f=>fs.readFileSync(R+'tests/'+f,'utf8')).join('\n');
const decl=new Map(),roots=[];
function ids(n,o){if(!n||typeof n!=='object')return;if(Array.isArray(n)){n.forEach(x=>ids(x,o));return;}if(n.type==='Identifier')o.add(n.name);for(const k in n)if(k!=='type'&&k!=='start'&&k!=='end'){if(n.type==='MemberExpression'&&k==='property'&&!n.computed)continue;if(n.type==='Property'&&k==='key'&&!n.computed&&!n.shorthand)continue;if(n.type==='MethodDefinition'&&k==='key')continue;ids(n[k],o);}}
const files={};for(const f of all){const src=fs.readFileSync(R+'js/'+f,'utf8'),ast=acorn.parse(src,{ecmaVersion:2023});files[f]=src;
 for(const n of ast.body){const u=new Set();
  if(n.type==='ExpressionStatement'&&n.expression.type==='CallExpression'&&n.expression.callee.name==='defChar'){ // fighter data: forget its draw methods
    const o=n.expression.arguments[0];for(const p of o.properties)if(/^draw[A-Z]/.test(p.key.name)){(files[f+'!']=files[f+'!']||[]).push([p.start,p.end]);}else ids(p.value,u);u.add('defChar');roots.push(u);continue;}
  ids(n,u);let names=null;if(n.type==='FunctionDeclaration'||n.type==='ClassDeclaration')names=[n.id.name];else if(n.type==='VariableDeclaration'&&n.declarations.every(d=>d.id.type==='Identifier'))names=n.declarations.map(d=>d.id.name);
  if(names){if(n.type==='VariableDeclaration'&&names.length>1)for(const d of n.declarations){const v=new Set();ids(d.init,v);decl.set(d.id.name,{f,n,u:v,group:names});}else decl.set(names[0],{f,n,u,group:names});}else roots.push(u);}}
const live=new Set(),q=[];const add=x=>{if(decl.has(x)&&!live.has(x)){live.add(x);q.push(x);}};roots.forEach(u=>u.forEach(add));
for(const x of decl.keys())if(new RegExp('(?<![\\w$.])'+x.replace(/\$/g,'\\$')+'(?![\\w$])').test(s3)||new RegExp('\\b'+x.replace(/\$/g,'\\$')+'\\b').test(tests))if(!['P','W','H','px','seg','sphere','mix','grade','star4Path'].includes(x)||/W|H|P/.test(x))add(x);
add('H');add('W');while(q.length)decl.get(q.pop()).u.forEach(add);
const dead=[...decl.keys()].filter(x=>!live.has(x));for(const f of all){const d=dead.filter(x=>decl.get(x).f===f);if(d.length)console.log(f+': '+d.join(' '));
 const partial=d.filter(x=>!decl.get(x).group.every(y=>!live.has(y)));if(partial.length)console.log('  partly used line, by hand: '+partial.join(' '));
 const cuts=new Map();for(const x of d)if(!partial.includes(x))cuts.set(decl.get(x).n.start,decl.get(x).n.end);for(const[a,b]of files[f+'!']||[])cuts.set(a,b);
 if(!cuts.size||dry)continue;let src=files[f];for(const[a0,b0]of[...cuts].sort((x,y)=>y[0]-x[0])){let a=a0,b=b0;if(src[b]===',')b++;while(src[b]===' '||src[b]===';')b++;if(src.startsWith('//',b))while(src[b]!=='\n')b++;const ls=src.lastIndexOf('\n',a-1)+1;if(!src.slice(ls,a).trim()){a=ls;if(src[b]==='\n')b++;for(;;){const p=src.lastIndexOf('\n',a-2)+1,l=src.slice(p,a);if(/^\s*\/\/(?! -{5})(?! ={5})/.test(l)&&p<a)a=p;else break;}}src=src.slice(0,a)+src.slice(b);}
 fs.writeFileSync(R+'js/'+f,src.replace(/\n{3,}/g,'\n\n'));}
