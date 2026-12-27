'use strict'
const $ = id => document.getElementById(id)
const esc = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const url = p => '../../' + p.split('/').map(encodeURIComponent).join('/')
const link = (p, label, cls='') => `<a class="${cls}" href="${url(p)}" target="_blank" rel="noopener">${esc(label)} ↗</a>`
const unique = list => [...new Set(list)]
const roleIds = Object.keys(roles)
const ai = roleIds.slice(0,11)
const capy = ['lulu','lumei']
const lookup = new Map()
for(const id of roleIds){
  for(const word of [id,roles[id][0].replaceAll(' ',''),...roles[id][1].split(' ')]){
    lookup.set(word.toLowerCase(),id)
  }
}
const nameOf = id => roles[id]?.[0] || (id === 'reference' ? '关联资料' : '待整理')
const castNames = r => Object.keys(r.cast).map(nameOf).join(' / ')
const label = r => Object.entries(r.cast).map(([id,v])=>nameOf(id)+' · '+v).join(' / ')
const scopeOrder = ['设定','衍生','镜头','试稿','资料','待整理']
const kindOrder = ['设定板','立绘','三视图','表情','侧脸','服装','局部细节','头像','动作','动图','精灵图','贴纸','二创','名画','关键帧','实物','封面','档案','场景参考','待整理']
const versionOrder = ['通用版','原版','Q版','冬装','雨夜版','交易室造型','经典版','Seed 版','黑衣版','官方头像','手绘版','动画版','像素版','社区版','终局铠甲','终局铠甲·芭蕾','蓝白校服','天鹅湖白裙','碎花围裙','经典重甲','经典金甲','居家/校服']
const isNaiwaSheet = r => r.cast.naiwa==='通用版' && r.kind==='设定板'
const isChibiSheet = r => r.kind==='设定板' && r.path.includes('/Q版人设图/')
const isCapySheet = r => r.kind==='设定板' && capy.some(id=>r.cast[id])
const kinds = r => isCapySheet(r) ? ['设定板','三视图','表情'] :
  isChibiSheet(r) ? ['设定板','三视图','表情','服装','局部细节'] :
  isNaiwaSheet(r) ? ['设定板','三视图'] : [r.kind]
const rank = (list,k) => list.includes(k) ? list.indexOf(k) : list.length
const collator = new Intl.Collator('zh-CN',{numeric:true})
const color = ['#e9e3ff','#dceafe','#ffebd9','#ebe9fe','#d7f5f2','#fff0c1','#f5ebd7','#e1f3eb','#fcf3d6','#e9e7fd','#f5ead5','#fbe2e6']
const allPaths = catalog.concat(typeof local === 'undefined' ? [] : local)
const byHash = new Map()
function searchable(r){
  const alias = Object.keys(r.cast).map(id=>roles[id]?.[1]).join(' ')
  const tags = isCapySheet(r) ? '噜噜噜妹 噜噜和噜妹 水豚 角色参考 设定图 人设图 正面 侧面 背面 '+roles[Object.keys(r.cast)[0]][2] :
    r.cast.naiwa==='通用版' ? (isNaiwaSheet(r)?'人设图 设定图 三视图 总图 角色参考 正面 侧面 背面 手部 足部':'局部 放大 特写') :
    ({'立绘':'全身 人设','局部细节':'道具 元素 局部 放大 特写 配饰','设定板':'人设图 设定图 三视图 表情 服装 局部 放大 道具',
    '三视图':'转面 视图','侧脸':'侧面 特写','精灵图':'动作 序列','贴纸':'表情包 梗图'})[r.kind] || ''
  return [label(r),castNames(r).replaceAll(' ',''),alias,tags,r.path,r.scope,r.source,r.kind,r.title,r.alpha?'透明 通道':''].join(' ').toLowerCase()
}
for(const r of allPaths){
  r.text = searchable(r)
  const group = byHash.get(r.hash) || []
  group.push(r)
  byHash.set(r.hash,group)
}
const priority = r => scopeOrder.indexOf(r.scope)*100000 + rank(kindOrder,r.kind)*1000 +
  rank(roleIds,Object.keys(r.cast)[0])*30 + rank(versionOrder,Object.values(r.cast)[0])
const sorted = (a,b)=>priority(a)-priority(b) || collator.compare(a.path,b.path)
for(const group of byHash.values()) group.sort(sorted)
const groups = [...byHash.values()]
const covers = new Map()
for(const id of roleIds){
  const row = id==='naiwa' ? catalog.find(isNaiwaSheet) :
    id==='thanos' ? catalog.find(r=>r.cast.thanos && r.path.includes('终局铠甲-四视图设定图.png')) :
    catalog.find(r=>r.cast[id] && (ai.includes(id) ? r.path.endsWith('/expressions-02.jpg') : r.kind==='立绘')) ||
    catalog.find(r=>r.cast[id] && (r.kind==='立绘' || r.kind==='设定板'))
  if(row) covers.set(id,row)
}
let picked = new Set()
let notes = new Map()
try { picked = new Set(JSON.parse(localStorage.getItem('meme-selection')||'[]').filter(h=>byHash.has(h))) } catch {}
try { notes = new Map(JSON.parse(localStorage.getItem('meme-notes')||'[]')) } catch {}
let current=[],shown=0,index=0, timer
let state={}
const query = $('query')
const viewer = $('viewer')
function msg(text){
  const el=$('toast')
  ;(document.querySelector('dialog[open]') || document.body).append(el)
  el.textContent=text
  clearTimeout(timer)
  timer=setTimeout(()=>el.textContent='',2200)
}
function home(){
  const card = (id,i)=>{
    const count=groups.filter(g=>g.some(r=>r.cast[id])).length
    const row=covers.get(id)
    const subtitle = ['原版 · Q版 · 冬装 · 雨夜','原版 · Q版 · 冬装 · 雨夜','原版 · Q版','原版 · Q版','官方头像 · 黑衣版'][i]
    return `<a href="#${id}" class="card"><div class="portrait" style="--color:${color[i % color.length]}">
      ${row?`<img src="${url(row.path)}" alt="">`:''}</div>
      <div class="info"><div class="line"><strong>${nameOf(id)}</strong><span>${count} 份</span></div>
      ${subtitle?`<small>${subtitle}</small>`:''}</div></a>`
  }
  const cards=roleIds.filter(id=>!capy.includes(id)).map(card)
  const countBy=f=>groups.filter(g=>g.some(f)).length
  function jump(key,title,count){
    return `<a class="action" href="#all?${key}">${title}<span>${count}</span></a>`
  }
  $('home').innerHTML=`<div class="title"><div><h1>角色总览</h1>
    <p>${roleIds.length} 位角色　 /　${groups.length} 份素材　 /　${countBy(r=>r.scope==='设定')} 份设定参考</p></div>
    <a class="action" href="#all">浏览全部素材　→</a></div>
    <h2 class="group">AI 娘 <span>11</span></h2>
    <div class="shelf">${cards.slice(0,11).join('')}</div>
    <h2 class="group">奶娃家族与小猪 <span>07</span></h2>
    <div class="shelf smallCards">${cards.slice(11,18).join('')}</div>
    <h2 class="group">水豚噜噜与噜妹 <span>02</span></h2>
    <div class="shelf smallCards">${capy.map((id,i)=>card(id,i+18)).join('')}</div>
    <h2 class="group">MJ 宇宙 <span>${String(cards.slice(18).length).padStart(2,'0')}</span></h2>
    <div class="shelf smallCards">${cards.slice(18).join('')}</div>
    <h2 class="group">按用途查找</h2>
    <div class="row quick">${kindOrder.slice(0,7).concat(['动作','精灵图','贴纸']).map(k=>jump('kind='+k,k,countBy(r=>kinds(r).includes(k)))).join('')}
    ${['镜头','试稿','资料','待整理'].map(s=>{const n=countBy(r=>r.scope===s);return n?jump('scope='+s,s,n):''}).join('')}</div>`
}
function navigate(){
  const [page,params]=location.hash.slice(1).split('?')
  const id=[...roleIds,'all','picked'].includes(page)?page:'home'
  state={id, ...Object.fromEntries([...new URLSearchParams(params)].filter(([k])=>['kind','scope','version'].includes(k)))}
  query.value=''
  query.placeholder=roleIds.includes(id)?'在 '+nameOf(id)+' 中搜索':'搜索角色、表情、服装或文件名'
  if(viewer.open) viewer.close()
  if($('comparison').open) $('comparison').close()
  render()
  window.scrollTo(0,0)
}
function options(){
  return ['all',...roleIds,'picked'].map(id=>`<option value="${id}" ${state.id===id?'selected':''}>${id==='all'?'全部角色':id==='picked'?'已选素材':nameOf(id)}</option>`).join('')
}
function heading(){
  const id=state.id, role=roles[id]
  let text=role?.[2] || (id==='picked'?'跨角色选择会保存在当前浏览器。选 2 至 4 份即可并排对照。':'可用空格组合关键词，例如「大肥鱼 Q版 侧脸」。点击图片看大图，点右上角加号选取。')
  let docs=role?link(ai.includes(id)||capy.includes(id)?'characters/'+id+'/README.md':links[id]||links.lore,'角色说明'):''
  if(ai.includes(id))docs+=link(links.aiGirls,'AI 娘总表')+link(links.credits,'来源与署名')
  if(capy.includes(id)){
    const partner=capy.find(other=>other!==id)
    docs+=`<a class="action" href="#${partner}">看${nameOf(partner)}</a>`
  }
  if(ai.slice(0,5).includes(id))docs+=link(links.ai,'人设与配音（旧五位）')
  if(ai.slice(0,3).includes(id))docs+=link(links.double,'补画说明')
  if(ai.slice(0,2).includes(id))docs+=link('Gemini-chan Universe/episodes/ep01/voices.html','EP01 试音')+link('Gemini-chan Universe/episodes/rain-pool/README.md','雨夜预演')
  if(id==='naiwa')docs='<a class="action" href="#naiwa?version=通用版">通用版五图</a>'+link(links.general,'通用提示词')+docs+link('naiwa-epic/assets/audio/','笑声音源')+link('naiwa-epic/SPEC.md','纪录片资料')
  $('heading').innerHTML=`<div class="crumb"><a href="#home">总览</a> / <select id="role" aria-label="切换角色">${options()}</select>
     <span class="muted">${esc(role?.[1]||'')}</span></div>
     <div class="title"><div><h1>${role?.[0] || (id==='picked'?'已选素材':'全部素材')}</h1><p>${text}</p></div>
     <div class="row">${docs}</div></div>`
  $('role').onchange=e=>location.hash=e.target.value
}
function versions(r){
  return roles[state.id]?[r.cast[state.id]]:Object.values(r.cast)
}
function matches(r,ignore){
  return (!state.scope||ignore==='scope'||state.scope===r.scope) &&
    (!state.kind||ignore==='kind'||kinds(r).includes(state.kind)) &&
    (!state.version||ignore==='version'||versions(r).includes(state.version))
}
function filters(rows){
  function facet(key,title,order){
    const present=unique(rows.filter(r=>matches(r,key)).flatMap(r=>key==='version'?versions(r):key==='kind'?kinds(r):[r[key]]))
    if(state[key]&&!present.includes(state[key])) present.push(state[key])
    present.sort((a,b)=>rank(order,a)-rank(order,b))
    if(present.length<=1&&!state[key])return ''
    return `<div class="row facet"><span>${title}</span>${['',...present].map(v=>
      `<button data-key="${key}" data-value="${esc(v)}" class="${(state[key]||'')===v?'on':''}">${esc(v||'全部')}</button>`).join('')}</div>`
  }
  $('filters').innerHTML=facet('scope','用途',scopeOrder)+facet('version','版本',versionOrder)+facet('kind','类型',kindOrder)
  $('filters').hidden=!$('filters').innerHTML
}
function updateTools(){
  $('basket').textContent=picked.size
  const batch=current.length && current.every(r=>picked.has(r.hash))
  const filtered=state.kind||state.scope||state.version||query.value
  $('tools').innerHTML=`<div class="row"><h2>${current.length} 份素材</h2>
    ${filtered?'<button data-do="reset">清除条件</button>':''}</div><div class="row">
    ${current.length?`<button data-do="batch">${batch?'取消本次筛选的选择':'全选筛选结果'}</button>`:''}
    ${state.id==='picked'&&picked.size?'<button data-do="clear">清空已选</button>':''}
    ${picked.size?`<a class="action" href="#picked">已选 ${picked.size}</a>`:''}
    ${picked.size>=2&&picked.size<=4?'<button class="primary" data-do="compare">并排对照</button>':''}
    ${current.length?'<button data-do="export">导出当前清单 ↓</button>':''}</div>`
}
function render(){
  const isHome=state.id==='home'
  $('home').hidden=!isHome
  $('library').hidden=isHome
  document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+(roles[state.id]?'all':state.id)))
  $('basket').textContent=picked.size
  if(isHome){if(!$('home').innerHTML)home();return}
  const terms=query.value.toLowerCase().trim().replace(/q\s*版/g,'q版').split(/\s+/)
  const people=terms.filter(t=>lookup.has(t)).map(t=>lookup.get(t))
  const others=terms.filter(t=>!lookup.has(t))
  const subject=roles[state.id]?state.id:people.length===1?people[0]:null
  const rows=allPaths.filter(r=>(!roles[state.id]||r.cast[state.id]) &&
    (state.id!=='picked'||picked.has(r.hash)) && people.every(id=>r.cast[id]) &&
    others.every(t=>subject&&['q版','原版'].includes(t)?r.cast[subject]?.toLowerCase()===t:
      r.text.includes(t)||notes.get(r.hash)?.toLowerCase().includes(t)))
  heading()
  filters(rows)
  const results=rows.filter(r=>matches(r)).sort(sorted)
  if(state.id==='naiwa')results.sort((a,b)=>Number(b.cast.naiwa==='通用版')-Number(a.cast.naiwa==='通用版'))
  const seen=new Set()
  current=results.filter(r=>!seen.has(r.hash)&&seen.add(r.hash))
  updateTools()
  $('results').replaceChildren()
  $('empty').hidden=!!current.length
  $('empty').innerHTML=state.id==='picked'&&!picked.size?'<p>还没有选择素材。点击图片右上角的加号即可加入。</p><a class="action" href="#all">浏览全部素材</a>':'<p>没有匹配的素材</p><button data-do="reset">清除筛选</button> <a class="action" href="#all">全部角色</a>'
  shown=0
  more()
}
function more(){
  const end=Math.min(current.length,shown+48)
  let html=''
  for(let i=shown;i<end;i++){
    const r=current[i], active=picked.has(r.hash)
    html+=`<article class="tile ${active?'selected':''}"><button class="open" data-view="${i}" title="${esc(r.path)}">
      <span class="preview"><img loading="lazy" decoding="async" src="${url(r.path)}" alt="${esc(r.title)}"></span>
      <span class="info"><b>${esc(r.title)}</b><small>${esc(label(r))}</small><small>${esc(r.source)} · ${r.w} × ${r.h}</small><small class="note">${esc(notes.get(r.hash)||'')}</small></span>
      </button><span class="chip">${esc(r.kind)}</span><button aria-label="选择 ${esc(r.title)}" aria-pressed="${active}" data-pick="${i}" class="pick ${active?'on':''}">${active?'✓':'+'}</button></article>`
  }
  $('results').insertAdjacentHTML('beforeend',html)
  shown=end
  $('more').hidden=shown===current.length
  $('more').textContent='继续显示 · 还剩 '+(current.length-shown)+' 份'
}

function savePicked(){
  try{localStorage.setItem('meme-selection',JSON.stringify([...picked]))}catch{msg('浏览器未开放本地存储，选择仅在本页有效')}
  if(state.id==='picked'&&!viewer.open){render(); return}
  for(const btn of document.querySelectorAll('[data-pick]')){
    const yes=picked.has(current[btn.dataset.pick].hash)
    btn.setAttribute('aria-pressed',String(yes))
    btn.classList.toggle('on',yes)
    btn.closest('article')?.classList.toggle('selected',yes)
    btn.textContent=btn.classList.contains('pick')?(yes?'✓':'+'):(yes?'✓ 已选取':'+ 加入已选')
  }
  updateTools()
}
const naiwaAreas = [
  ['三视图',.30,.26,1.64],['捧腹大笑',.845,.28,3.5],
  ['表情',.50,.64,1.65],['手部',.33,.88,1.55],['足部',.82,.88,2.8]
]
function focusArea(area){
  const box=$('canvas'),img=$('big')
  const row=current[index]
  if(isChibiSheet(row)||isCapySheet(row)){
    // 水豚设定板上下两排，AI 娘 Q 版设定板左右分栏。
    const regions=isCapySheet(row) ? [[.5,.30,1,.60],[.5,.80,1,.40]] :
      [[.35,.5,.70,1],[.845,.265,.31,.53],[.845,.63,.31,.33],[.845,.87,.31,.28]]
    const [x,y,w,h]=regions[area]
    box.classList.add('zoom')
    img.style.width=Math.min(box.clientWidth/w,box.clientHeight*row.w/row.h/h)+'px'
    img.style.height='auto'
    box.scrollTo(img.width*x-box.clientWidth/2,img.height*y-box.clientHeight/2)
    return
  }
  if(isNaiwaSheet(row)){
    const [,x,y,scale]=naiwaAreas[area]
    box.classList.add('zoom')
    img.style.width=Math.min(box.clientWidth*scale,box.clientHeight*(area<2?2.9:6))+'px'
    img.style.height='auto'
    box.scrollTo(img.width*x-box.clientWidth/2,img.height*y-box.clientHeight/2)
    return
  }
  const bands={
    gemini:[.17,.4,.62,.86],deepseek:[.15,.43,.66,.88],claude:[.15,.4,.62,.88],
    chatgpt:[.18,.42,.63,.87],doubao:[.16,.43,.65,.88]
  }
  const y=bands[Object.keys(row.cast)[0]]?.[area] || .5
  box.classList.add('zoom')
  img.style.width=Math.min(row.w,box.clientWidth*(area===0?2.5:2.1),box.clientHeight*3.7*row.w/row.h)+'px'
  img.style.height='auto'
  const left=area===0||area===2?(img.width-box.clientWidth)/2:area===1&&row.cast.gemini?img.width*.17:0
  box.scrollTo(left,img.height*y-box.clientHeight/2)
}
function show(i){
  index=(i+current.length)%current.length
  const r=current[index],refs=byHash.get(r.hash),yes=picked.has(r.hash)
  const paths=refs.map((v,j)=>`<div class="path">
    <strong>${esc(v.source)}</strong> · ${esc(v.scope)}${catalog.includes(v)?'':' · 本机'}
    <code>${esc(v.path)}</code><div class="row">
    ${link(v.path,'原图','action')}<button data-copy="${j}">复制相对路径</button>
    ${v.doc?link(v.doc,'说明'):''}</div></div>`).join('')
  const areas=isCapySheet(r)?['三视图','表情']:isNaiwaSheet(r)?naiwaAreas.map(a=>a[0]):['三视图','表情','服装','局部细节']
  const regions=r.kind==='设定板'?`<p>放大设定板区域</p><div class="row">${areas.map((t,j)=>`<button data-area="${j}">${t}</button>`).join('')}</div>`:''
  $('detail').innerHTML=`<div class="stage"><div class="canvas" id="canvas"><img id="big" src="${url(r.path)}" alt="${esc(r.title)}" width="${r.w}" height="${r.h}" data-do="zoom"></div>
    <div class="ops"><button aria-label="上一张" data-do="prev">←</button>
    <span>${index+1} / ${current.length}</span><button aria-label="下一张" data-do="next">→</button>
    <button data-do="zoom">原尺寸 / 适应</button><button data-do="bg">切换底色</button></div></div>
    <aside><div class="line"><span class="muted">${esc(r.scope)}　/　${esc(r.kind)}</span><button data-do="close" aria-label="关闭预览">关闭　×</button></div>
    <h2>${esc(r.title)}</h2><p>${esc(label(r))}</p><p>${r.w} × ${r.h} px · ${esc(r.path.split('.').pop().toUpperCase())}${r.alpha?' · 含透明通道':''}</p>
    <div class="row"><button data-pick="${index}" class="${yes?'on':''}">${yes?'✓ 已选取':'+ 加入已选'}</button>${link(r.path,'打开原图','action')}</div>
    ${regions}<hr><label for="memo"><strong>我的备注</strong> <small id="memoState">仅存当前浏览器</small></label>
    <input id="memo" placeholder="可搜索，例如 EP03 首选" maxlength="300" value="${esc(notes.get(r.hash)||'')}">
    <hr><strong>来源与文件 · ${refs.length}</strong>
    ${r.source==='AI 补画'?'<p>背面或遮挡处包含推定细节，使用前请查看补画与署名说明。</p>':''}
    ${r.path.includes('/assets/characters/')?`<p>${link(links.credits,'底图署名与许可')}　${r.doc===links.double?link(links.double,'双版使用说明'):''}</p>`:''}
    ${paths}</aside>`
  $('memo').oninput=e=>{
    const value=e.target.value.trim()
    if(value)notes.set(r.hash,value)
    else notes.delete(r.hash)
    const tag=document.querySelectorAll('.note')[index]
    if(tag)tag.textContent=value
    try{
      localStorage.setItem('meme-notes',JSON.stringify([...notes]))
      $('memoState').textContent='已保存到此浏览器'
    }catch{ $('memoState').textContent='仅本页有效，请导出清单' }
  }
  if(!viewer.open)viewer.showModal()
  viewer.scrollTop=0
}
function compare(){
  const dlg=$('comparison')
  const items=[...picked].map(hash=>current.find(r=>r.hash===hash)||byHash.get(hash)[0])
  dlg.innerHTML=`<div class="line"><h2>并排对照</h2><button data-do="close">关闭　×</button></div>
    <div class="compare" style="--n:${items.length}">${items.map(r=>`<div><a href="${url(r.path)}" target="_blank" rel="noopener">
    <img src="${url(r.path)}" alt="${esc(r.title)}"><b>${esc(r.title)} ↗</b></a><p>${esc(label(r))}</p><small>${esc(r.source)} · ${r.w} × ${r.h}</small></div>`).join('')}</div>`
  dlg.showModal()
}
function exportList(){
  const rows=[['角色与版本','用途','类型','名称','来源','宽','高','透明通道','相对路径','说明','相同文件的其他路径','SHA-256','我的备注']]
  for(const r of current)rows.push([label(r),r.scope,r.kind,r.title,r.source,r.w,r.h,r.alpha?'有':'无',r.path,r.doc,
    byHash.get(r.hash).filter(v=>v!==r).map(v=>v.path).join(' | '),r.hash,notes.get(r.hash)||''])
  const cell=v=>'"'+String(v).replace(/^[=+@\-]/,"'$&").replaceAll('"','""')+'"'
  const blob=new Blob(['\ufeff',rows.map(row=>row.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'})
  const anchor=document.createElement('a')
  anchor.href=URL.createObjectURL(blob)
  anchor.download='角色档案-'+(roles[state.id]?.[0]||state.id)+'-'+current.length+'.csv'
  anchor.click()
  setTimeout(()=>URL.revokeObjectURL(anchor.href),3000)
}
async function copy(j,btn){
  const path=byHash.get(current[index].hash)[j].path
  try{
    await navigator.clipboard.writeText(path)
    btn.textContent='已复制'
  }catch{
    const range=document.createRange()
    range.selectNodeContents(btn.closest('.path').querySelector('code'))
    window.getSelection().removeAllRanges()
    window.getSelection().addRange(range)
    btn.textContent='请按 Ctrl+C'
  }
}
function reset(){
  query.value=''
  state={id:state.id}
  sync()
}
function sync(){
  const {id,...facets}=state
  const params=new URLSearchParams(Object.entries(facets).filter(([,v])=>v)).toString()
  history.replaceState(null,'','#'+id+(params?'?'+params:''))
  render()
}
const actions={
  compare, reset, export:exportList,
  clear(){picked.clear();savePicked()},
  batch(){
    const remove=current.every(r=>picked.has(r.hash))
    for(const r of current)remove?picked.delete(r.hash):picked.add(r.hash)
    savePicked()
  },
  prev(){show(index-1)},next(){show(index+1)},
  close(){document.querySelector('dialog[open]')?.close()},
  zoom(){
    const canvas=$('canvas')
    $('big').removeAttribute('style')
    canvas.classList.toggle('zoom')
    canvas.scrollTo((canvas.scrollWidth-canvas.clientWidth)/2,(canvas.scrollHeight-canvas.clientHeight)/2)
  },
  bg(){
    const el=$('canvas')
    el.className=el.className.replace(/ (dark|check)/,'')+(el.classList.contains('dark')?' check':el.classList.contains('check')?'':' dark')
  }
}
document.addEventListener('click',e=>{
  const el=e.target.closest('button,[data-do],a')
  if(!el)return
  const d=el.dataset
  if(d.do)actions[d.do]()
  else if(d.key){state[d.key]=d.value;sync()}
  else if(d.view!==undefined)show(+d.view)
  else if(d.pick!==undefined){
    const hash=current[d.pick].hash
    if(picked.has(hash))picked.delete(hash)
    else picked.add(hash)
    savePicked()
  }else if(d.copy!==undefined)copy(+d.copy,el)
  else if(d.area!==undefined)focusArea(+d.area)
  else if(el.hash===location.hash && el.getAttribute('href')?.startsWith('#'))navigate()
})
document.addEventListener('error',e=>{
  if(e.target.tagName==='IMG'){
    e.target.classList.add('broken')
    e.target.alt='原文件不可用，请刷新索引'
  }
},true)
query.addEventListener('input',()=>{
  if(state.id==='home'){
    state={id:'all'}
    history.pushState(null,'','#all')
  }
  render()
  window.scrollTo(0,0)
})
document.addEventListener('keydown',e=>{
  if(viewer.open&&e.target.id!=='memo'){
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault()
      show(index+(e.key==='ArrowLeft'?-1:1))
    }
  }else if(!viewer.open&&!$('comparison').open&&e.key==='/'&&e.target!==query){
    e.preventDefault()
    query.focus()
  }
})
viewer.addEventListener('close',()=>{
  $('detail').replaceChildren()
  if(state.id==='picked'||query.value)render()
})
$('more').onclick=more
window.addEventListener('hashchange',navigate)
$('stats').textContent=`${allPaths.length} 个文件路径 · 已合并 ${allPaths.length-groups.length} 个重复项 · ${typeof local==='undefined'?'仅仓库索引':'含本机索引'}`
navigate()
