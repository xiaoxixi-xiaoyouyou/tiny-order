'use strict';
const el = sel => document.querySelector(sel);
const nav = el('#nav'), main = el('#content');
const chapters = [
  ['起步 · 跑出第一行', '01', '从保存文件到第一次提交'],
  ['基础 · 写出规则', '04', '函数、分支、列表和字典'],
  ['组合 · 让程序工作', '10', '模块、读报错、类和独立小项目'],
  ['过渡 · 数据与梯度', '14', '从手算一个参数到自动求导'],
  ['训练 · 神经网络', '20', '搭网络、更新参数、看验证结果'],
  ['毕业 · Transformer', '23', '注意力、残差与下一个词']
];
const references = {
  start:['Python 中文教程 · 数字、字符串和列表','https://docs.python.org/zh-cn/3.12/tutorial/introduction.html'],
  flow:['Python 中文教程 · 循环与函数','https://docs.python.org/zh-cn/3.12/tutorial/controlflow.html'],
  lists:['Python 中文教程 · 列表、元组与字典','https://docs.python.org/zh-cn/3.12/tutorial/datastructures.html'],
  modules:['Python 中文教程 · 模块','https://docs.python.org/zh-cn/3.12/tutorial/modules.html'],
  io:['Python 中文教程 · 输入和输出','https://docs.python.org/zh-cn/3.12/tutorial/inputoutput.html'],
  classes:['Python 中文教程 · 类','https://docs.python.org/zh-cn/3.12/tutorial/classes.html'],
  git:['Pro Git 中文版 · 第 2、3 章','https://git-scm.com/book/zh/v2'],
  tensor:['PyTorch · 张量及常用操作','https://docs.pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html'],
  onehot:['PyTorch · one_hot 的输入和输出','https://docs.pytorch.org/docs/2.8/generated/torch.nn.functional.one_hot.html'],
  autograd:['PyTorch · 自动微分','https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html'],
  nn:['PyTorch · 搭建模型','https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html'],
  optim:['PyTorch · 优化模型参数','https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html'],
  loss:['PyTorch · 交叉熵的输入和形状','https://docs.pytorch.org/docs/2.8/generated/torch.nn.CrossEntropyLoss.html'],
  attention:['原论文第 3.2 节 · 注意力示意图','https://arxiv.org/pdf/1706.03762#page=4'],
  transformer:['Attention Is All You Need · 选读结构图','https://arxiv.org/abs/1706.03762']
};
let win = /win/i.test(navigator.platform);
try { if (sessionStorage.osName) win=sessionStorage.osName==='win'; } catch(e) {}
const progressFile = decodeURIComponent(location.pathname).endsWith('我的进度.html');
const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
const cmd = s => win ? s : s.replace(/\bpython (?=(work\/|scratch\.|go\.py|--version|-m ))/g,'python3 ');
const info = s => esc(cmd(s)).replace(/((?:python3?|git) (?:work\/s\d+\.py|scratch\.py|go\.py(?: (?:\d+|g[1-5]|demo|all|compare|play))?|status|diff|log))(?=[，。！？、\s]|$)/g,'<code>$1</code>');
const text = s => `<p>${info(s)}</p>`;
const link = (url,title) => `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(title)} ↗</a>`;
const resource = key => link(references[key][1],references[key][0]);
const button = (route, label, ghost=false) => `<a href="#${route}" class="button${ghost?' ghost':''}">${esc(label)}</a>`;
const details = (name, body, open=false) => `<details${open?' open':''}><summary>${esc(name)}</summary>${body}</details>`;
const code = s => `<div class="snip"><pre><code>${esc(s)}</code></pre><button type="button" data-copy>复制</button></div>`;
const terminal = s => code(cmd(s));
const item = (head,body,i) => `<div class="step"><span class="index">${i+1}</span><div>${head?`<h3>${esc(head)}</h3>`:''}${body}</div></div>`;
const steps = arr => arr.map((s,i)=>item('',text(s),i)).join('');
const state = k => !RECORDS[k]?'未做':RECORDS[k].stale?'待复测':RECORDS[k].ok?'通过':'再试';
const done = ROUTE.filter(k=>state(k)==='通过').length;
const first = ROUTE.find(k=>state(k)!=='通过') || 'track';
const labels = {'未做':'','通过':'✓','再试':'↻','待复测':'◌'};
function tabs(){
  return `<div class="tabs" aria-label="选择电脑系统"><button data-os="win" aria-pressed="${win}">Windows</button><button data-os="mac" aria-pressed="${!win}">macOS / Linux</button></div>`;
}
function side(key){
  let markup = `<div class="amount">${progressFile?`<strong>${done} / ${ROUTE.length}</strong> 已通过<div class="bar"><i style="width:${100*done/ROUTE.length}%"></i></div>`:'离线手册 · 27 个任务 + 5 次 Git'}</div>`;
  function row(id,label){
    const s=state(id);
    return `<a href="#${id}" ${key===id?'aria-current="page"':''} class="${s==='再试'?'retry':''}">${BOOK[id]?`<code>${id.toUpperCase()}</code>`:''}${esc(label)}<span title="${s}">${labels[s]}</span></a>`;
  }
  markup+=row('start','从这里开始')+row('setup','准备电脑与终端');
  for(const k of ROUTE){
    const chapter=chapters.find(c=>c[1]===k);
    if(chapter) markup+=`<h3>${chapter[0]}</h3>`;
    markup+=row(k,BOOK[k].title);
  }
  nav.innerHTML=markup+'<h3>自助工具</h3>'+row('tools','排错、资料和 AI 约定')+row('track','我的学习记录');
  const selected=nav.querySelector('a[aria-current]');
  if(selected && (selected.offsetTop<nav.scrollTop+50 || selected.offsetTop>nav.scrollTop+nav.clientHeight-100)) nav.scrollTop=selected.offsetTop-130;
}
function start(){
  return `<section class="hero"><div><div class="eyebrow">饮品店编程课 · 零基础</div>
    <h1>先接一张单，<br>再教电脑接下一张。</h1>
    <p>从改一句招呼开始，亲手写一位能分清两杯饮料的小店员。最后，让一个小型 Transformer 学会这件事。</p>
    ${button('setup','第一次写代码，从这里开始 →')}</div>
    <div class="tray" aria-hidden="true"><div class="cup"><div class="glass">01</div>红茶</div><div class="cup"><div class="glass">02</div>牛奶</div></div></section>
    <section class="ticket">
      <div class="between"><b>第一张订单</b><span class="small">两位顾客 · 堂食</span></div>
      <p>一号点了红茶，二号点了牛奶。假设二号来取饮料，你会递哪一杯？</p>
      <div class="actions"><button data-pick="0">红茶</button><button data-pick="1">牛奶</button><button data-swap>交换两人的饮料</button></div>
      <div id="pickResult" role="status">红茶　牛奶　堂食　取　二号　→　？</div>
    </section>
    <div class="actions">${button(progressFile?first:'01',progressFile?'继续上次进度':'电脑准备好了，去第 01 关',true)}<a href="#tools">我想问 AI，哪些问题合适？</a></div>
    <h2>一间店，六段路</h2>
    <p>每次学一点，先猜结果，亲手运行，读反馈再改。前 15 个编程任务只用 Python 自带的工具。Git 穿插其中。等你能自己写完一批订单的处理流程，再去接触神经网络。</p>
    <div class="grid">${chapters.map(([name,k,desc])=>`<a href="#${k}" class="tile"><div class="small">从 ${k} 开始</div><strong>${name}</strong><span class="small">${desc}</span></a>`).join('')}</div>
    <h2>第一次上课，到哪里停？</h2>
    <p>建议先做第 01 至 03 关。能让电脑显示自己想说的话、找零、问候不同客人，就去 G1 存下第一版。后面的时间只是参考，难的关可以分几次做。</p>
    <p class="tip">这本手册不联网打分。写完在终端自测，项目会生成「我的进度.html」。重新打开或刷新那一页，才会看到最新记录。</p>`;
}
function setup(){
  return `<div class="eyebrow">开店准备 · 先把文件跑起来</div><h1>你的第一天</h1>
  <p class="lead">你只需要一个写代码的窗口和一个运行命令的窗口。先分清在哪儿输入，再按顺序试。</p>
  ${tabs()}
  ${item('先解压，再找文件',`<p>把整个压缩包解压到一个单独的文件夹。打开后应该能同时看见 <code>go.py</code>、<code>work</code> 和本手册。这个位置叫项目根目录。不要在压缩包预览里编辑，也不要只把手册移出去。</p>`,0)}
  ${item('准备 Python 和编辑器',`<p>推荐 64 位 Python 3.12，也可以用 3.11。先看下一步的版本检查，已经有合适版本就不用重装。需要时去 ${link('https://www.python.org/downloads/','Python 官网')} 安装。${win?'选择 Windows 的安装程序，若有 Add Python to PATH 选项就勾选，安装后重新打开终端。':'macOS 可用官方安装包。Linux 可用系统包管理器安装 Python 3.12 及其 venv 组件。'}</p>
  <p>编辑器可以用 ${link('https://code.visualstudio.com/','VS Code')} 的“文件 → 打开文件夹”，选含 go.py 的目录。关闭 AI 自动补全。也可以用 Python 自带的 IDLE 的 File → Open 打开 .py 文件。只在编辑窗口里写 Python 代码。</p>`,1)}
  ${item('在项目根目录打开终端',`<p>${win?'在文件资源管理器打开项目根目录。点地址栏，输入 cmd 并回车。这里统一用命令提示符，不用切到 PowerShell。':'macOS 打开“终端”，输入 cd 和一个空格，从访达把项目根目录拖到终端后按回车。Linux 可以在项目目录右键选“在终端打开”。'}</p><p>在终端一行一行输入，按回车运行。第一行输出文件列表，应能看见 go.py。第二行输出 Python 的版本。</p>${terminal((win?'dir':'ls')+'\npython --version')}
    <p class="small">如果开头是 &gt;&gt;&gt;，你在 Python 交互窗口。先输入 exit() 回车，再回到系统终端。${win?'若 python 找不到且 py -3.12 --version 可用，后续把命令开头的 python 换成 py -3.12。':''}</p>`,2)}
  ${item('试运行，今天不安装深度学习库',`<p>第一条命令展示示例订单，不会训练。第二条运行你要改的第一个文件，应当看到“准备中”。</p>${terminal('python go.py demo\npython work/s01.py')}
  <p>练习示例时，在编辑器打开“文件 → 新建文本文件”，输入代码，点“另存为”。选项目根目录，文件名填 <code>scratch.py</code>，用 <code>${cmd('python scratch.py')}</code> 运行。确认扩展名是 .py，不能多一个 .txt。这个文件不会计分。</p>`,3)}
  ${item('到 G1 再用 Git',`<p>现在也可以先运行下面的命令。能看到版本号就准备好了。找不到时从 ${link('https://git-scm.com/downloads','Git 官网')} 安装，重开终端复查。Git 会帮你随时找回旧版本。</p>${code('git --version')}`,4)}
  <div class="footer"><a href="#tools">命令跑不起来？看常见错误</a>${button('01','开始第 01 关 →')}</div>`;
}
function torchSetup(){
  const activate=win?'.venv\\Scripts\\activate.bat':'source .venv/bin/activate';
  const install=win?'python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu\npython -m pip install -r requirements.txt':'python3 -m pip install -r requirements.txt';
  return details('到这里再安装 PyTorch · 首次约需数分钟',`<p>先在根目录确认 Python 为 3.11 或 3.12。虚拟环境把这个项目的库与电脑上其他项目隔开。创建只做一次，每次重开终端重新执行第二行激活。初次下载需要网络，训练只用 CPU。</p>
   ${tabs()}${terminal('python -m venv .venv\n'+activate)}
   <p>${win?'请使用 Windows 的命令提示符（cmd）。先安装 CPU 版，再补齐依赖。':'Mac 的 Apple 芯片机型可直接使用下面命令。Linux 如需避免额外的显卡包，先运行以下第一条 CPU 安装命令。'}</p>
   ${!win?details('仅 Linux · 先安装 CPU 版',code('python3 -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu')):''}
   ${code(install)}${terminal('python -c "import torch; print(torch.__version__)"')}
   <p class="small">版本号应以 2.8.0 开头。没有对应安装包时，先查 ${link('https://pytorch.org/get-started/locally/','PyTorch 安装页')} 核对系统与芯片。Intel Mac 通常需要换到受支持的电脑或 Linux 环境。无需安装 CUDA。</p>`,true);
}
function quiz(q){
  return `<div class="card quiz"><div class="small">想一想 · 先猜再试</div><strong>${esc(q[0])}</strong><div class="answers">${q.slice(1,3).map((a,i)=>`<button data-quiz="${i}">${esc(a)}</button>`).join('')}</div><div role="status" id="quizResult"></div></div>`;
}
function graph(values,label){
  const min=Math.min(...values,0), max=Math.max(...values,0.0001);
  const py=v=>100-90*(v-min)/(max-min || 1);
  const points=values.map((v,i)=>[10+480*i/Math.max(1,values.length-1),py(v)].join(',')).join(' ');
  return `<div class="plot"><svg viewBox="0 0 500 112" role="img" aria-label="${esc(label)}"><path d="M10 10 V100 H490" fill="none" stroke="#95b4a8"/><path d="M10 ${py(0)} H490" stroke="#95b4a8" stroke-dasharray="4 5"/><polyline fill="none" stroke="#006657" stroke-width="2.6" points="${points}"/></svg><div class="small">${esc(label)}</div></div>`;
}
function bridge(k){
  if(k==='13')return details('动手前 · 你已经会读这些 Python 吗？',
   '<p>先遮住下半段，在纸上标出参数、循环变量和最后的返回值。看完就关掉这个例子，独立完成这关。</p>'+
   code('from math import sqrt as root\n\ndef longest(values):\n    best = 0\n    for v in values:\n        if v > best:\n            best = v\n    return root(best)\n\nprint(longest([4, 16, 9]))')+
   '<p>as 是给导入的函数起别名。先追踪 best 三次的值，然后用草稿验证。试着把列表换成空列表，再讲一遍什么时候函数结束。</p>'+
   '<p>进入后半程前，确认你可以不看例子写一个函数，遍历两行列表，查一次词典，把结果装进列表并交回。能用一对括号调用对象上的方法。能根据行号看懂一次下标错误。卡住时回到 04–12 做对应小题。</p>',true);
  return details('先动手读懂父类、参数名和连续调用',code('class Label:\n    def __init__(self, text):\n        self.text = text\n\nclass Tag(Label):\n    def __init__(self, text, color):\n        super().__init__(text)\n        self.color = color\n\ntag = Tag(color="蓝", text="  tea  ")\nprint(tag.text.strip().upper(), tag.color)')+
   '<p>Tag 继承 Label。先请父类保存文字，再保存自己的颜色。创建时用参数名传值，不必按原顺序。strip 去除两端空白，upper 转大写。先预测，再在草稿里试。把最后一行拆成三行，确认每个句点前的对象是什么。</p>',true);
}
function journey(k){
  const note=k==='14'?'指着输入的第二个词说出它该预测谁。试着交换两杯，重新填目标行。':
  k==='22'?'浅层网络先把五个词各变成 10 个数，摊平成 50 个输入。隐藏层有 48 个单元，最后给 10 种词打分。它只用目标行最后一格计分。':
  '每个编号先查到 32 个数。两个块保持长度 5 和宽度 32，输出层为每个位置给 10 种词打分。训练时五列都算损失，试单只取最后一列。';
  return `<section class="card"><h3>跟踪一张订单</h3>
   <div class="sequence">${[['输入','红茶','牛奶','堂食','取','二号'],['目标','牛奶','堂食','取','二号','牛奶']].map(row=>row.map((w,i)=>i?`<span>${w}</span>`:`<b>${w}</b>`).join('')).join('')}</div>
   <p>${note}</p>
   <p class="small">第一位客人有 4 种选择，第二位选不同的饮料，有 3 种。再乘 3 种用餐方式和 2 个号牌，共 72 张单。对每种有序饮料组合，留出一种用餐方式用于验证。两种号牌一起留出。</p></section>`;
}
function widget(id){
  if(id==='15') return `<section class="card"><h3>调一调 · 学习率</h3><p>用另一笔账练习。两张票共 12 元，初猜一张 3 元。拖动滑块看 10 次更新后的票价。</p>
  <label for="rate">学习率 <b id="rateValue"></b></label><input type="range" id="rate" min="0" max=".6" step=".025" value=".1">
  <div id="prices" aria-live="polite"></div><div class="small">试试 0、0.25、0.50 和 0.60。这只是一次小实验，公式在上文中。</div></section>`;
  if(id==='23') return `<section class="card"><h3>点一行，看看它能参考哪些词</h3><div id="mask" class="mask"></div><label><input type="checkbox" id="future"> 允许看未来</label>
    <p class="tip" id="maskNote" aria-live="polite"></p></section>`;
  return '';
}
function metrics(m){
  if(!m||!m.loss) return '';
  const firstLoss=m.loss[0],lastLoss=m.loss[m.loss.length-1];
  return `<div class="card"><h3>本次训练 · 种子 ${m.seed}</h3>${graph(m.loss,'损失按更新顺序排列 · 第一步 '+firstLoss.toFixed(4)+' → 最后一步 '+lastLoss.toFixed(4)+' · 共 '+m.loss.length+' 步')}
  <strong>训练 ${m.train}/48　验证 ${m.valid}/24　固定猜红茶 6/24</strong>
  <p class="small">${m.task==='lm'?'损失取五个位置的平均。':'损失只统计取杯的位置。'}命中数只看最终取杯。</p>
  ${m.misses.length?'<p>错单举例</p>'+m.misses.map(text).join(''):'<p>这批验证单全对。换一种没见过的饮料会怎样？</p>'}</div>`;
}
function historyBox(k){
  const r=RECORDS[k];
  if(!r) return '';
  return `<section class="tip ${r.stale||!r.ok?'warn':'good'}"><b>${state(k)} · 已自测 ${r.tries} 次</b>
   ${r.stale?'<p>这个练习或它依赖的代码改过了，以下是上次结果，请重新自测。</p>':''}
   ${r.deps?'<p>会用到之前的练习，可以先复测 '+r.deps.map(n=>`<a href="#${esc(n)}">${esc(n)}</a>`).join('、')+'</p>':''}${r.seen?text(r.seen)+text(r.hint):''}${r.log?`<pre class="log">${esc(r.log)}</pre>`:''}</section>${metrics(r.metrics)}`;
}

function lesson(k){
  const l=BOOK[k],git=k.startsWith('g'),idx=ROUTE.indexOf(k),next=ROUTE[idx+1],prev=ROUTE[idx-1];
  const example=l.example?`<h2>先在草稿里试一试</h2>
      <p class="small">${k==='14'?'这是一张对照表。':`示例放在根目录的 scratch.py 里。终端运行 <code>${cmd('python scratch.py')}</code>，它不参与评分。`}</p>${code(l.example)}`:'';
  return `<div class="between"><div class="eyebrow"><b>${k.toUpperCase()} / ${git?'GIT':'PY'}</b> ${idx+1} / 32 · 约 ${l.minutes} 分钟</div>
    <a class="small" href="#setup">准备电脑</a></div>
    <h1>${esc(l.title)}</h1><p class="lead">${esc(l.goal)}</p>
    ${git?'<span class="file">实际操作 · 项目根目录的终端</span>':`<span class="file">编辑　work/s${k}.py</span>`}
    ${l.uses.length?`<p class="small">会用到　${l.uses.map(u=>`<a href="#${u}">${u} ${esc(BOOK[u].title)}</a>`).join('　')}</p>`:''}
    ${historyBox(k)}
    ${k==='16'?torchSetup():''}
    ${k==='01'?`<div class="tip">现在先打开 work/s01.py，先不动它。在终端运行 <code>${cmd('python work/s01.py')}</code>，然后读下面两段话。</div>`:''}
    ${k==='g1'?`<p class="tip">Git 管理你的文件版本。这里的 Git 命令都在终端逐行输入。先读每一步的操作说明，不要把命令写进 .py。</p>`:''}
    ${k==='13'||k==='20'?bridge(k):''}
    <h2>这一关要弄懂什么</h2>${l.concept.map(text).join('')}
    ${example}${widget(k)}${quiz(l.quiz)}${k==="14"||k==="22"||k==="27"?journey(k):""}
    <h2>${git?'在终端一步步练':'回到作业 · work/s'+k+'.py'}</h2>
    ${git?l.ops.map(([title,action,commands],i)=>item(title,text(action)+code(commands),i)).join(''):steps(l.steps)}
    ${details('卡住了，给我一个提示',text(l.hint))}
    <section class="card"><h3>在终端自测</h3>${terminal('python go.py '+k)}
    <p>先看实际结果，改动一处，保存，再运行同一条命令。可以无限重试。遇到看不懂的错误，先查<a href="#tools">排错页</a>。</p>
    <p class="small">${progressFile?'运行后刷新本页，查看上次自测反馈。':'运行后，打开项目根目录新生成的「我的进度.html」，查看结果和下一步。'}</p></section>
    <h2>不用提示再做一次</h2>${text(l.tryout)}
    ${!git&&idx>3?details('Git 习惯 · 存下这一关','<p>如果打算保存这份版本，先看差异。确认只包含自己的改动，给提交写一句能说明变化的文字。没有变化时无需重复提交。</p>'+code('git status --short\ngit diff -- work/s'+k+'.py\ngit add work/s'+k+'.py\ngit diff --staged\ngit commit -m "完成第 '+k+' 关的练习"\ngit log -1 --oneline')):''}
    <section class="card"><h3>先查资料，再向 AI 提问</h3><p>${resource(l.ref)}</p>
    <p>${esc(l.ai)}</p><p class="small">可以追问原理、术语和报错。不要让 AI 写出作业、直接改文件、执行 Git 练习或给完整解法。合上对话，自己写。</p></section>
    <div class="footer"><a href="#${prev||'setup'}">← ${prev?prev.toUpperCase()+' '+BOOK[prev].title:'准备电脑'}</a>
    ${button(next||'track',next?next.toUpperCase()+' '+BOOK[next].title+' →':'回顾全部练习 →')}</div>`;
}
function tools(){
  const issues=[
    ['找不到 python 或者找不到 go.py','先查 Python 版本。再运行 '+(win?'dir':'ls')+'，同一层应列出 go.py 和 work。若没有，按准备页重新打开终端。'],
    ['运行后仍是旧结果','确认改的是正在运行的目录下的 work 文件。先保存，再按 ↑ 和回车重新测试。刷新网页并不会运行 Python。'],
    ['SyntaxError 或 IndentationError','从报错指出的行和前一行开始查。成对的英文括号、引号、行末的冒号、行首四个空格往往是第一批值得检查的地方。'],
    ['函数打印了正确结果，自测却说 None','在草稿里把函数的返回值赋给一个变量，再打印这个变量。检查 return 和 print 的区别。'],
    ['IndexError、KeyError、TypeError','在出错行前打印对象本身、type 和适用时的 len。检查下标、键和传入函数的数据类型。'],
    ['导入失败或没有 torch','在根目录通过 go.py 启动。若你已到第 16 关，重开终端后先重新激活项目虚拟环境。检查安装和运行使用的是同一个 Python。'],
    ['张量形状或梯度出错','分别记录每一步的 shape、dtype、requires_grad。用只有一张订单的小批次试一次。输出中第一处和计划不同的维度值得回看。'],
    ['Git 提示冲突或者提交失败','执行 git status。先看当前分支和冲突文件，检查文件是否已保存和暂存。未弄懂影响前，不要使用强制推送、清理命令或 reset --hard。'],
    ['我通过后又改了前面的文件','运行 python go.py。它会标出依赖变化的关卡。提交毕业版本前运行 python go.py all。Git 关保存的是上次检查结果，重跑时才读取当前历史。']
  ];
  return `<div class="eyebrow">遇到问题，先缩小范围</div><h1>排错与资料</h1>
   <p>只改一个地方，先记下你以为会发生什么，再观察实际发生了什么。修好后重跑刚才失败的输入。</p>
   ${tabs()}${issues.map(([q,a])=>details(q,text(a))).join('')}
   <h2>可以问 AI，到哪里停？</h2><p>用它解释一个概念、给官方资料指路、读懂一条报错，或者请它用别的主题出一道问题。先说明自己已经试过什么。作业代码、修正方案、思考题和 Git 操作都由你自己完成。</p>
   <p class="tip">可以这样问　“请只解释这里的术语，再问我一个能帮助定位问题的问题。不要给出本题代码、伪代码、答案或命令清单。”</p>
   <p>项目里的 AGENT.md 和 AGENTS.md 写着同一份约定。部分工具不读取这些文件，请自己遵守。不要粘贴隐私、令牌或账号信息。</p>
   <h2>想多试几个 Git 命令？</h2>
   ${details('只读历史 · 谁改过哪一行',text('在完成 G2 后，查看笔记的变动历史和每行对应的最后一次提交。翻页时按 q 退出。')+code('git log --oneline -- journal.txt\ngit blame journal.txt\ngit show HEAD:journal.txt\ngit branch -avv\ngit reflog -5'))}
   ${details('撤销实验 · 只碰练习文件',text('先在 G5 结束后确保工作区干净。在根目录新建临时文件 draft.txt，写一句话。只练习取消暂存和舍弃这份临时文件的一次新改动，不碰作业。')+code('git add draft.txt\ngit reset HEAD -- draft.txt\ngit status --short')+text('reset 在这里带了文件路径，仅取消这一个文件的暂存。再次暂存它作为保险，然后在编辑器里追加一句可以丢弃的话。')+code('git add draft.txt')+text('确认刚追加的内容可以丢弃后才执行下面的 restore。对比暂存版与工作区。最后取消暂存并在编辑器移走自己新建的临时文件。')+code('git diff -- draft.txt\ngit restore -- draft.txt\ngit restore --staged draft.txt'))}
   ${details('进阶选学 · 在一次性副本中练 rebase、cherry-pick 和 checkout',text('G5 完成后再试。下面所有练习都在 .practice/extra 里进行。不要推送。先克隆，配置临时身份，从 main 创建 note。')+code('git clone .practice/desk.git .practice/extra\ngit -C .practice/extra config user.name "Practice"\ngit -C .practice/extra config user.email "practice@example.invalid"\ngit -C .practice/extra checkout -b note')+text('在 extra 副本里追加一行 journal.txt，提交。切到 main，在该副本里修改 team.txt 并保存。')+code('git -C .practice/extra add journal.txt\ngit -C .practice/extra commit -m "新增笔记"\ngit -C .practice/extra switch main')+text('确认 team.txt 的修改是在上面切回 main 之后再做。保存并查看分叉。')+code('git -C .practice/extra add team.txt\ngit -C .practice/extra commit -m "更新值班"\ngit -C .practice/extra log --graph --oneline --all -6\ngit -C .practice/extra switch note\ngit -C .practice/extra rebase main\ngit -C .practice/extra log --graph --oneline --all -6')+text('rebase 把自己的笔记提交放到更新后的 main 之后，比较前后的提交编号。最后从 main 开一个新分支，只挑选笔记提交。')+code('git -C .practice/extra switch -c selected main\ngit -C .practice/extra cherry-pick note\ngit -C .practice/extra log --graph --oneline --all -6'))}
   <h2>查资料的入口</h2>
   <p>查一个目标就好。比如先在文档里查 shape 的含义，然后在草稿里验证一组数。</p>
   <ul>${Object.values(references).map(([name,url])=>`<li>${link(url,name)}</li>`).join('')}</ul>
   <p class="small">课程编排参考了吴恩达参与讲授的 ${link('https://www.coursera.org/learn/neural-networks-deep-learning','Neural Networks and Deep Learning')} 和 ${link('https://www.coursera.org/learn/nlp-sequence-models','Sequence Models')} 的公开课程介绍。项目题目与测试独立编写。</p>`;
}
function track(){
  return `<div class="eyebrow">进度保存在你自己的电脑上</div><h1>${progressFile?done+' / 32 已通过':'我的学习记录'}</h1>
    ${progressFile?'<p>下表显示这份进度页上次生成时的状态。修改过文件后运行命令，再刷新本页。</p>':'<p>当前打开的是初始手册。运行任意一关的终端自测后，项目根目录会生成 <b>我的进度.html</b>。打开那份文件看自己的成绩。</p>'}
    ${terminal(progressFile?'python go.py':'python go.py 1')}
    <p class="small">重试不限次数。○ 未做，✓ 通过，↻ 再试，◌ 已改动需复测。Git 关显示上次运行的结果。练习记录不随 Git 上传。</p>
    ${first!=='track'?button(first,'去 '+first.toUpperCase()+' · '+BOOK[first].title):'<p class="tip good">全套检查已经通过。试着离开手册独立解释一次训练和一次提交。</p>'}
    ${ROUTE.map(k=>`<a class="listrow ${state(k)==='再试'?'retry':''}" href="#${k}"><code>${k.toUpperCase()}</code> ${BOOK[k].title}<b>${labels[state(k)]||'○'} ${state(k)}${RECORDS[k]?' · '+RECORDS[k].tries+' 次':''}</b></a>`).join('')}
    ${['22','27'].map(k=>RECORDS[k]?.metrics?`<h2>${BOOK[k].title} · ${state(k)}</h2>${metrics(RECORDS[k].metrics)}`:'').join('')}`;
}
function priceDemo(){
  const rate=Number(el('#rate').value);
  el('#rateValue').textContent=rate.toFixed(3);
  const values=[3];
  for(let i=0;i<10;i++) values.push(6-3*Math.pow(1-4*rate,i+1));
  el('#prices').innerHTML=graph(values,`票价从 3.00 变到 ${values[10].toFixed(2)}，目标为 6.00。横轴是更新次数，纵轴是票价。`)+`<div class="log">前 4 个值　${values.slice(0,4).map(n=>n.toFixed(2)).join(' → ')}</div>`;
}
let selectedRow=2;
function maskDemo(){
  const words=['红茶','牛奶','堂食','取','二号'];
  const allow=el('#future').checked;
  let html='<small>位置</small>'+words.map(w=>`<b>${w}</b>`).join('');
  words.forEach((w,i)=>{
    html+=`<button data-row="${i}" aria-pressed="${selectedRow===i}">${i} ${w}</button>`;
    words.forEach((_,j)=>{html+=`<span class="${i===selectedRow?'active ':''}${j<=i?'seen':allow?'future':''}">${j<=i?'可见':allow?'越界':'×'}</span>`;});
  });
  el('#mask').innerHTML=html;
  el('#maskNote').textContent='当前位置 '+selectedRow+'。能看到 '+words.slice(0,allow?5:selectedRow+1).join('、')+'。'+(allow&&selectedRow<4?'这里提前看到了本来要预测的词。':'当前词可以参考自身。');
}
function show(reset=true){
  const key=location.hash.slice(1).toLowerCase() || (progressFile?'track':'start');
  side(key);
  main.innerHTML=BOOK[key]?lesson(key):key==='tools'?tools():key==='setup'?setup():key==='track'?track():start();
  document.title=(BOOK[key]?.title || (key==='track'?'学习记录':'从第一行 Python 到 Transformer'))+' · 两杯之间';
  if(el('#rate')){el('#rate').oninput=priceDemo;priceDemo();}
  if(el('#future')){el('#future').onchange=maskDemo;maskDemo();}
  if(reset) window.scrollTo(0,0);
  nav.classList.remove('show');el('#navToggle').setAttribute('aria-expanded','false');
}
el('#navToggle').onclick=()=>{const open=nav.classList.toggle('show');el('#navToggle').setAttribute('aria-expanded',String(open));};
nav.onclick=e=>{if(e.target.closest('a')){nav.classList.remove('show');el('#navToggle').setAttribute('aria-expanded','false');}};
document.addEventListener('click',async e=>{
  const b=e.target.closest('button');
  if(!b) return;
  if(b.hasAttribute('data-copy')){
    const block=b.parentNode.querySelector('code');
    try{await navigator.clipboard.writeText(block.textContent);b.textContent='已复制';}
    catch(err){const r=document.createRange();r.selectNodeContents(block);window.getSelection().removeAllRanges();window.getSelection().addRange(r);b.textContent='已选中';}
    setTimeout(()=>{b.textContent='复制';},1600);
  } else if(b.dataset.os){
    win=b.dataset.os==='win';try{sessionStorage.osName=b.dataset.os;}catch(err){}show(false);
  } else if(b.dataset.quiz!==undefined){
    const q=BOOK[location.hash.slice(1).toLowerCase()].quiz;
    document.querySelectorAll('[data-quiz]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn===b)));
    const result=el('#quizResult');
    const ok=Number(b.dataset.quiz)===q[3];
    result.className='tip '+(ok?'good':'warn');
    result.textContent=ok?'判断正确。'+q[4]:'再想一下。'+BOOK[location.hash.slice(1).toLowerCase()].quizHint;
  } else if(b.dataset.row!==undefined){selectedRow=Number(b.dataset.row);maskDemo();}
  else if(b.dataset.pick!==undefined || b.hasAttribute('data-swap')){
    const status=el('#pickResult');
    const swap=b.hasAttribute('data-swap');
    if(swap) status.dataset.swapped=status.dataset.swapped==='y'?'n':'y';
    const rev=status.dataset.swapped==='y',names=rev?['牛奶','红茶']:['红茶','牛奶'];
    document.querySelectorAll('.cup').forEach((cup,i)=>{
      cup.lastChild.textContent=names[i];cup.querySelector('.glass').style.background=names[i]==='牛奶'?'#f5f1d7':'#c98448';
      cup.querySelector('.glass').style.color=names[i]==='牛奶'?'#163c35':'#fff6e3';
      cup.classList.toggle('active',!swap&&i===1);
    });
    el('.ticket p').textContent=`一号点了${names[0]}，二号点了${names[1]}。现在二号来取饮料，你会递哪一杯？`;
    const chosen=['红茶','牛奶'][b.dataset.pick];
    status.textContent=names.join('　')+'　堂食　取　二号　→　'+(swap?'？':chosen===names[1]?chosen+'。对了！试试交换两杯。':'再看一眼，二号最初点了什么？');
  }
});
window.addEventListener('hashchange',()=>show());
show();
