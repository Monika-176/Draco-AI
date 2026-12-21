import React, {useState} from 'react';
import {ArrowUpRight, ChevronRight} from 'lucide-react';

const label = key => key.replace(/_/g,' ').replace(/^./, c=>c.toUpperCase()).replace(/\b(tam|sam|som|mvp|gtm|url)\b/gi, x=>x.toUpperCase());
function Value({value}) {
  if(value == null || value === '') return <small>Not provided</small>;
  if(Array.isArray(value)) return value.length ? <ul>{value.map((item,i)=><li key={i}><Value value={item}/></li>)}</ul> : <small>None reported</small>;
  if(typeof value === 'object') return <dl>{Object.entries(value).map(([k,v])=><div key={k}><dt>{label(k)}</dt><dd><Value value={v}/></dd></div>)}</dl>;
  if(typeof value === 'string' && /^https?:\/\//i.test(value)) return <a href={value} target="_blank" rel="noreferrer">{value} <ArrowUpRight size={14}/></a>;
  return <span>{String(value)}</span>;
}
function MobileCompetitorDetails({data}) {
  const {competitors = [], gaps, differentiation_suggestions, competitive_insights,
    errors, limitations, ...supporting} = data;
  const groups = [
    ['Findings and opportunities', {competitive_insights, gaps, differentiation_suggestions}],
    ['Errors and limitations', {errors, limitations}],
    ['Evidence and report details', supporting]
  ];
  return <section className="mobile-competitor panel" aria-label="Competitor report details">
    {competitors.map((item,index) => <details key={index}><summary>{item.name || 'Competitor'} details</summary><Value value={item}/></details>)}
    {groups.map(([title,fields]) => {
      const values = Object.fromEntries(Object.entries(fields).filter(([,v]) => v != null));
      return Object.keys(values).length > 0 && <details key={title}><summary>{title}</summary><Value value={values}/></details>;
    })}
  </section>;
}
export default function Report({kind,data,error}) {
  const [filter,setFilter]=useState('');
  const {research,...metadata}=data || {};
  const entries=Object.entries(kind==='market_research' && research ? {...metadata,...research} : data || {});
  const [tier,setTier]=useState('');
  const tiers=['must_have_features','should_have_features','nice_to_have_features'];
  const largestTier=Math.max(1,...tiers.map(key=>data?.[key]?.length || 0));
  return <div className="report">{error && <p className="error" role="alert">{error}</p>}
    {kind==='mvp_recommendations' && tiers.some(k=>data?.[k]?.length) && <section className="panel"><h2>Feature priorities</h2><p>Select a tier to inspect its features.</p><div className="tier-chart">{tiers.map(k=><button key={k} aria-pressed={tier===k} onClick={()=>setTier(tier===k?'':k)}>{label(k).replace(' features','')}<span aria-hidden="true"><i style={{width:(100*(data?.[k]?.length || 0)/largestTier)+'%'}}/></span><b>{data?.[k]?.length || 0}</b></button>)}</div></section>}
    {kind==='competitor_analysis' && data?.competitors?.length>0 && <section className="panel"><h2>Competitive landscape</h2><div className="table-scroll"><table><caption>Competitor comparison</caption><thead><tr><th scope="col">Competitor</th><th scope="col">Category</th><th scope="col">Relevance</th></tr></thead><tbody>{data.competitors.map((c,i)=><tr key={i}><th scope="row">{c.name}</th><td>{c.category}</td><td><Value value={c.relevance}/></td></tr>)}</tbody></table></div></section>}
    {kind==='competitor_analysis' && entries.length>0 && <MobileCompetitorDetails data={data}/>}
    {!entries.length && <p className="panel">This analysis returned no findings.</p>}
    {kind==='market_research' && entries.length>0 && <label>Research section<select value={filter} onChange={e=>setFilter(e.target.value)}><option value="">All sections</option>{entries.map(([key])=><option key={key} value={key}>{label(key)}</option>)}</select></label>}
    <div className={kind==='swot'?'matrix':'chapters '+kind}>{entries.filter(([key])=>(!filter || key===filter) && (!tier || !tiers.includes(key) || tier===key)).map(([key,value])=>
      <section className={'chapter '+key} key={key}><h2>{label(key)}</h2>
      {key==='competitors' && Array.isArray(value) ? value.map((item,i)=><details key={i}><summary>{item.name || 'Competitor'} <small>{item.category}</small><ChevronRight size={16}/></summary><Value value={item}/></details>) :
      key==='market_size' && value ? <div className='estimates'>{Object.entries(value).map(([metric,estimate])=><section key={metric}><h3>{label(metric)}</h3><strong>{estimate?.value || 'Not estimated'}</strong>{estimate && <details><summary>Evidence</summary><Value value={estimate}/></details>}</section>)}</div> : Array.isArray(value) && value.some(v=>v && typeof v==='object') ? value.map((v,i)=><details key={i}><summary>{String(v?.name || v?.risk || v?.channel || v?.topic || v?.phase || label(key)+' '+(i+1))}<ChevronRight size={16}/></summary><Value value={v}/></details>) : <Value value={value}/>}</section>)}</div></div>;
}
