import React,{useEffect,useRef,useState} from 'react';
import {LayoutDashboard,SquarePen,History,FileText,Globe2,ChartNoAxesCombined,ScanSearch,Grid2X2,ShieldCheck,Layers3,Route,AlertTriangle,MessagesSquare,ArrowUpRight,ArrowRight,Sun,Moon,Menu,PanelLeftClose,PanelLeftOpen,ChevronRight,Compass,FolderOpen,CheckCircle2} from 'lucide-react';
import IdeaForm from './components/IdeaForm';
import AdvisorChat from './components/AdvisorChat';
import Report from './components/Report';
import Atlas from './components/Atlas';
import {extractStartupIdea} from './services/api';

const workspace=[
  ['dashboard','Dashboard',LayoutDashboard],['validate','Validate idea',SquarePen],['history','Session history',History]
];
const agents=[
  ['idea','Venture profile',FileText,'The problem, solution, and customers behind your idea.'],
  ['market_research','Market research',Globe2,'Explore market signals and the evidence behind them.','research_error'],
  ['market_opportunity','Market opportunity',ChartNoAxesCombined,'Understand market size, trends, and customer segments.','market_opportunity_error'],
  ['competitor_analysis','Competitor analysis',ScanSearch,'Compare competing products and identify market gaps.','competitor_error'],
  ['swot','SWOT matrix',Grid2X2,'Map internal strengths against external opportunities.'],
  ['risks','Risk register',ShieldCheck,'Review potential risks and their mitigation plans.'],
  ['mvp_recommendations','MVP roadmap',Layers3,'Prioritize the features that belong in a first release.','mvp_error'],
  ['gtm_strategy','Go-to-market',Route,'Explore positioning, acquisition channels, and launch plans.','gtm_error'],
  ['errors','Errors',AlertTriangle,'Review reported errors and incomplete results for this venture.'],
  ['advisor','Startup advisor',MessagesSquare,'Ask follow-up questions grounded in your analysis.']
];
const pages=[...workspace,...agents];
const resolvePage=()=>pages.find(([id])=>id===location.hash.slice(1))?.[0] || 'dashboard';
const groups=[
  ['Market intelligence','Research, opportunity & competitors',[1,2,3],Globe2,'blue'],
  ['Strategic assessment','Venture profile, SWOT & risk',[0,4,5],Compass,'amber'],
  ['Launch planning','Product, distribution & advisory',[6,7,8,9],Route,'green']
];
function reportData(id,record){
  if(id==='swot' || id==='risks'){
    const output=record?.swot_risk_analysis;
    if(!output)return null;
    const {swot,risks,...evidence}=output;
    return id==='swot'?{...swot,...evidence}:{risks,...evidence};
  }
  return record?.[id];
}
function reportError(id,errorKey,record){
  if(id==='swot' || id==='risks'){
    const messages=record?.swot_risk_analysis?.errors?.map(e=>e?.message).filter(Boolean);
    return messages?.length?messages.join(' '):undefined;
  }
  return record?.[errorKey];
}
function ErrorsPage({record}) {
  if (!record) return null;
  const sections = agents.filter(([id]) => !['idea', 'risks', 'errors', 'advisor'].includes(id)).map(([id, title, , , errorKey]) => {
    const report = id === 'swot' ? record.swot_risk_analysis : record[id];
    const displayTitle = id === 'swot' ? 'SWOT and risk analysis' : title;
    const messages = [];
    if (errorKey && record[errorKey]) messages.push(record[errorKey]);
    if (Array.isArray(report?.errors)) {
      report.errors.forEach((err) => {
        const msg = typeof err === 'string' ? err : [err?.stage || err?.category, err?.message].filter(Boolean).join(': ');
        if (msg && !messages.includes(msg)) messages.push(msg);
      });
    }
    const status = report?.status;
    const isIncomplete = ['partial', 'error', 'no_results'].includes(status);
    const notes = isIncomplete && Array.isArray(report?.limitations)
      ? report.limitations.filter(Boolean)
      : [];
    if (!messages.length && !isIncomplete) return null;
    return {id, title: displayTitle, status, messages, notes};
  }).filter(Boolean);

  if (!sections.length) {
    return <div className="panel blank">
      <CheckCircle2/>
      <h2>No errors reported</h2>
      <p>All analysis agents completed without errors for {record.idea?.startup_name || 'this venture'}.</p>
    </div>;
  }

  return <div className="report">
    <section className="partial-notice" role="status">
      <strong>{record.idea?.startup_name || 'Current venture'} — {sections.length} section{sections.length === 1 ? '' : 's'} with errors or incomplete results</strong>
      <p>Select a section below to open its full report.</p>
    </section>
    <div className="chapters">
      {sections.map(({id, title, status, messages, notes}) => <section key={id} className="chapter">
        <h2>{title}{status && status !== 'success' ? ` (${status})` : ''}</h2>
        {messages.length > 0 && <ul>{messages.map((msg, i) => <li key={i}><span className="error">{msg}</span></li>)}</ul>}
        {notes.length > 0 && <>
          <small>Reasons / limitations</small>
          <ul>{notes.map((note, i) => <li key={i}>{note}</li>)}</ul>
        </>}
        <a href={'#'+id}>Open {title} <ArrowRight size={14}/></a>
      </section>)}
    </div>
  </div>;
}
export default function App(){
  const [page,setPage]=useState(resolvePage),[compact,setCompact]=useState(false),[mobile,setMobile]=useState(false);
  const [theme,setTheme]=useState(document.documentElement.dataset.theme);
  const [records,setRecords]=useState([]),[record,setRecord]=useState(null),[pending,setPending]=useState(false),[error,setError]=useState('');
  const lock=useRef(false),heading=useRef(null);
  const [,title,,description,errorKey]=pages.find(item=>item[0]===page);
  useEffect(()=>{const update=()=>{setPage(resolvePage());setMobile(false)};window.addEventListener('hashchange',update);return ()=>window.removeEventListener('hashchange',update)},[]);
  useEffect(()=>{heading.current?.focus({preventScroll:true});window.scrollTo(0,0)},[page]);
  useEffect(()=>{const mq=matchMedia('(prefers-color-scheme: dark)');const sync=()=>{try{if(localStorage.getItem('draco-theme'))return}catch{/* ignore unavailable storage */}const next=mq.matches?'dark':'light';document.documentElement.dataset.theme=next;setTheme(next)};mq.addEventListener('change',sync);return ()=>mq.removeEventListener('change',sync)},[]);
  function toggleTheme(){const next=theme==='dark'?'light':'dark';document.documentElement.dataset.theme=next;setTheme(next);try{localStorage.setItem('draco-theme',next)}catch{/* ignore unavailable storage */}}
  function go(id){location.hash=id;setMobile(false)}
  async function submit(payload){
    if(lock.current)return;
    lock.current=true;setPending(true);setError('');
    try{const data=await extractStartupIdea(payload);const item={...data,idea:data.idea || data,created:new Date()};setRecords(prev=>[item,...prev]);setRecord(item);go('dashboard')}
    catch(e){setError(e.message);go('validate')}
    finally{lock.current=false;setPending(false)}
  }
  const nav=(items)=>items.map(([id,text,Icon])=><a href={'#'+id} key={id} title={text} onClick={()=>setMobile(false)} aria-current={page===id?'page':undefined}><Icon size={18}/><span>{text}</span></a>);
  const history=records.length?<div className="history">{records.map((item,i)=><button key={i} onClick={()=>{setRecord(item);go('dashboard')}}><FileText/><span><strong>{item.idea.startup_name}</strong><small>{item.idea.industry}</small></span><time>{item.created.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'})}</time><ChevronRight size={16}/></button>)}</div>:<div className="empty"><FolderOpen/><div><strong>No validations yet</strong><p>Your completed analyses will appear here for this session.</p></div></div>;
  return <div className={'shell '+(compact?'compact ':'')+(mobile?'mobile-open':'')} onKeyDown={e=>{if(e.key==='Escape')setMobile(false)}}>
    <a className="skip" href="#content" onClick={e=>{e.preventDefault();heading.current?.focus()}}>Skip to content</a>
    <aside><div className="brand"><img src={import.meta.env.BASE_URL+'draco.svg'} alt=""/><b>Draco AI</b><button className="collapse" title="Hide sidebar" aria-label="Hide sidebar" onClick={()=>setCompact(true)}><PanelLeftClose size={18}/></button></div><nav aria-label="Main navigation"><small>Workspace</small>{nav(workspace)}<small>Analysis suite</small>{nav(agents)}</nav></aside>
    <div className="body"><header className="top">{compact && <><b className="compact-brand"><img src={import.meta.env.BASE_URL+'draco.svg'} alt=""/>Draco AI</b><button className="sidebar-reopen" title="Show sidebar" aria-label="Show sidebar" onClick={()=>setCompact(false)}><PanelLeftOpen size={18}/></button></>}<button className="mobile-menu" aria-label="Toggle navigation" aria-expanded={mobile} onClick={()=>setMobile(!mobile)}><Menu size={20}/></button><b className="mobile-brand"><img src={import.meta.env.BASE_URL+'draco.svg'} alt=""/>Draco AI</b><span className="desktop-crumb">Workspace</span><ChevronRight size={14}/><strong>{title}</strong><button className="theme" title={'Switch to '+(theme==='dark'?'light':'dark')+' theme'} aria-label={'Switch to '+(theme==='dark'?'light':'dark')+' theme'} onClick={toggleTheme}>{theme==='dark'?<Sun/>:<Moon/>}</button></header>
    <main id="content"><div className="page-head"><div><small className="eyebrow">{page==='dashboard'?'Intelligence workspace':agents.some(a=>a[0]===page)?'Analysis suite':'Workspace'}</small><h1 tabIndex="-1" ref={heading}>{page==='dashboard'?'Workspace overview':title}</h1></div>{page==='dashboard' && <span className="session"><i/>Current session</span>}</div>
    {pending && <div role="status" className="processing"><strong>Analyzing your venture</strong><p>Research and synthesis are in progress. You can explore the workspace while you wait.</p><div/></div>}
    {page==='dashboard' && <><section className="hero"><div><small>{record?'CURRENT VENTURE':'AI-POWERED STARTUP IDEA VALIDATOR'}</small><h2>{record?record.idea.startup_name:'Venture intelligence'}</h2><p>{record?record.idea.solution:'Transforming ideas into informed startup decisions.'}</p><button className="hero-btn" onClick={()=>go(record?'idea':'validate')}>{record?'Open venture profile':'Validate your idea'}<ArrowRight size={17}/></button></div><Atlas/></section>
    {record && <div className="kpis">{[['Industry',record.idea.industry],['Target audience',record.idea.target_audience],['Identified risks',record.swot_risk_analysis?.risks?.length]].filter(([,v])=>v!=null).map(([k,v])=><div key={k}><small>{k}</small><strong>{v}</strong></div>)}</div>}
    <div className="section-head"><h2>Analysis suite</h2></div><div className="suite">{groups.map(([name,sub,ids,Icon,color])=><section key={name}><div className={'icon '+color}><Icon/></div><h3>{name}</h3><p>{sub}</p>{ids.map(i=><a key={i} href={'#'+agents[i][0]}>{agents[i][1]}<ArrowUpRight size={15}/></a>)}</section>)}</div>
    <div className="section-head"><h2>Recent validations</h2><a href="#history">View history <ArrowRight size={14}/></a></div>{history}</>}
    <div hidden={page!=='validate'}><p className="intro">Describe your idea to generate a research-backed venture analysis.</p>{error && <p className="error" role="alert">{error}</p>}<IdeaForm isLoading={pending} onSubmitIdea={submit}/></div>
    {page==='history' && history}
    {description && <><p className="intro">{description}</p>{!record?<div className="panel blank"><Compass/><h2>Start with a venture brief</h2><p>Validate an idea to open its {title.toLowerCase()}.</p><button className="primary" onClick={()=>go('validate')}>Validate your idea <ArrowRight size={16}/></button></div>:page==='errors'?<ErrorsPage record={record}/>:page!=='advisor' && <Report key={page} kind={page} data={reportData(page,record)} error={reportError(page,errorKey,record)}/>}</>}
    {record && <div hidden={page!=='advisor'}><AdvisorChat key={record.created.getTime()+'-'+(record.idea?.startup_name||'')} analysisResult={{...record,...record.idea,idea:undefined,created:undefined}}/></div>}
    </main><footer>Developed by Team Draco</footer></div></div>
}
