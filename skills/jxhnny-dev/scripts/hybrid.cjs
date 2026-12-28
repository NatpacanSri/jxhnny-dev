// Read-only review hints for a trusted JS/TS checkout. Never evaluate PR code.
const {execFileSync} = require('node:child_process')
const ts = require(require.resolve('typescript', {paths:[process.cwd()]}))
const git = (...args) => execFileSync('git', args, {encoding:'utf8',maxBuffer:128*1024*1024})
const commit = ref => git('rev-parse','--verify','--end-of-options',ref+'^{commit}').trim()
const [from,to] = process.argv.slice(2)
if (!from || !to) throw Error('Usage: node hybrid.cjs BASE HEAD')
const head = commit(to)
const target = commit(from)
const base = git('merge-base',target,head).trim()
const source = p => /\.[cm]?[jt]sx?$/.test(p) && !/(^|\/)(node_modules|dist|vendor)\//.test(p)
const changed = new Set(git('diff','--no-renames','--name-only','-z',base,head,'--').split('\0').filter(source))
const removed = new Map(), live = new Set(), declarations = new Map()
const before = new Set(), hints = []
const id = ts.isIdentifier
function visitFile(path,text,old) {
  const file = ts.createSourceFile(path,text,ts.ScriptTarget.Latest,true)
  const loc = n => path+':'+(file.getLineAndCharacterOfPosition(n.getStart(file)).line+1)
  function hint(n,reason) {
    const key = path+' '+reason+' '+n.getText(file).slice(0,70)
    if(old) before.add(key)
    else if(!before.has(key)) hints.push(loc(n)+' '+reason)
  }
  function visit(n) {
    if(ts.isPropertyAccessExpression(n) && id(n.name)) {
      const key = n.name.text
      if(old) removed.set(key,loc(n)+' '+n.getText(file).slice(-80))
      else live.add(key)
    }
    if(!old && ts.isElementAccessExpression(n) && ts.isStringLiteral(n.argumentExpression))
      live.add(n.argumentExpression.text)
    if(!old && ts.isPropertyAssignment(n) && (id(n.name)||ts.isStringLiteral(n.name))) {
      const key=n.name.text
      if(removed.has(key)) {
        if(!declarations.has(key)) declarations.set(key,[])
        declarations.get(key).push(loc(n))
      }
    }
    if(changed.has(path)) {
      if(ts.isDebuggerStatement(n) || n.kind===ts.SyntaxKind.AnyKeyword) hint(n,'check '+n.getText(file))
      if(ts.isFunctionDeclaration(n) && n.name && /^[A-Z]/.test(n.name.text) && !ts.isSourceFile(n.parent))
        hint(n,'nested function '+n.name.text+' — check mount identity')
      if(ts.isVariableDeclaration(n) && n.initializer && id(n.name)) {
        let expr=n.initializer
        while(ts.isParenthesizedExpression(expr)) expr=expr.expression
        if(ts.isJsxElement(expr)||ts.isJsxSelfClosingElement(expr)||ts.isJsxFragment(expr)) {
          const block=n.parent.parent.parent
          if(ts.isBlock(block) && block.statements.some(s=>s.pos>=n.end && ts.isIfStatement(s) &&
              /\breturn\b/.test(s.getText(file)) && !s.getText(file).includes(n.name.text)))
            hint(n,'JSX before alternate return: '+n.name.text)
        }
      }
    }
    ts.forEachChild(n,visit)
  }
  visit(file)
}
function scan(ref,old) {
  const files=git('ls-tree','-rz',ref).split('\0').filter(Boolean).map(row=>{
    const split=row.indexOf('\t')
    return [row.slice(0,split).split(' ')[2],row.slice(split+1)]
  }).filter(([,p])=>source(p)&&(!old||changed.has(p)))
  if(!files.length)return 0
  const raw=execFileSync('git',['cat-file','--batch'],{input:files.map(([sha])=>sha+'\n').join(''),maxBuffer:128*1024*1024})
  let i=0
  for(const [sha,p] of files) {
    const start=raw.indexOf(10,i)+1
    const [oid,type,size]=raw.toString('ascii',i,start-1).split(' ')
    if(oid!==sha||type!=='blob') throw Error('Unexpected object '+p)
    i=start+Number(size)+1
    visitFile(p,raw.toString('utf8',start,i-1),old)
  }
  return files.length
}
scan(base,true)
const count=scan(head,false)
const candidates = []
for (const [key,paths] of declarations) {
  if (!live.has(key)) candidates.push(['No remaining direct property read:',removed.get(key),'→',paths.slice(0,3).join(', '),'count',paths.length].join(' '))
}
candidates.push(...hints)
if (process.argv[4] === '--json') {
  console.log(JSON.stringify({base_sha:target,head_sha:head,merge_base:base,changed:changed.size,scanned:count,candidates}))
} else {
  console.log('Review candidates only. Changed JS/TS:',changed.size,'Head scanned:',count)
  for (const hint of candidates) console.log(hint)
}
