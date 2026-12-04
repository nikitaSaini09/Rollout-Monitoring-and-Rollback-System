import React from 'react';
export function PageTitle({eyebrow,title,description,action}){return <div className="page-title"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>{action}</div>}
export function Stat({label,value,sub,icon:Icon,tone='blue'}){return <div className="stat-card"><div className="stat-top"><span>{label}</span><span className={`stat-icon ${tone}`}><Icon size={17}/></span></div><strong>{value??'—'}</strong><small>{sub}</small></div>}
export function Panel({title,sub,children,action}){return <section className="panel"><div className="panel-head"><div><h3>{title}</h3>{sub&&<p>{sub}</p>}</div>{action}</div>{children}</section>}
export function Empty({children='No data available yet.'}){return <div className="empty">{children}</div>}
export function Badge({children,tone='neutral'}){return <span className={`badge ${tone}`}>{children}</span>}
export const fmt=(n,d=1)=>Number(n||0).toFixed(d);
