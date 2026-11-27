import { useSearchParams } from "react-router";
import { useState } from "react";
import { Copy, Play, RotateCcw, ShieldAlert } from "lucide-react";

const methods = ["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS"];

export function meta(){return [{title:"API Playground — DECAN API HUB"}]}

export default function Playground(){
  const [params] = useSearchParams();
  const [method,setMethod]=useState("GET");
  const [url,setUrl]=useState(params.get("url") || "https://jsonplaceholder.typicode.com/todos/1");
  const [headers,setHeaders]=useState("");
  const [body,setBody]=useState("");
  const [result,setResult]=useState("");
  const [meta,setMeta]=useState<{status:number;duration:number}|null>(null);
  const [loading,setLoading]=useState(false);
  const run=async()=>{
    setLoading(true);setResult("");setMeta(null);
    const started=performance.now();
    try{
      const response=await fetch("/api/v1/playground/execute",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({method,url,headers:headers?JSON.parse(headers):{},body:body||undefined})});
      const text=await response.text();
      setMeta({status:response.status,duration:Math.round(performance.now()-started)});
      try{setResult(JSON.stringify(JSON.parse(text),null,2))}catch{setResult(text)}
    }catch(e){setResult(e instanceof Error?e.message:"Request failed")}
    finally{setLoading(false)}
  };
  return <div className="page playground-page"><div className="container"><div className="page-heading compact"><div><div className="eyebrow">DEVELOPER TOOL</div><h1>API Playground</h1><p>Execute outbound requests through the platform's guarded execution layer.</p></div></div><div className="security-banner"><ShieldAlert size={18}/><span><strong>Protected execution.</strong> The server rejects local/private destinations and revalidates redirects. Do not enter secrets into URLs or request bodies.</span></div><div className="playground"><section className="panel request-panel"><div className="request-line"><select value={method} onChange={e=>setMethod(e.target.value)}>{methods.map(m=><option key={m}>{m}</option>)}</select><input value={url} onChange={e=>setUrl(e.target.value)} placeholder="https://api.example.com/v1/resource"/><button className="button button-primary" onClick={run} disabled={loading}>{loading?<span className="spinner"/>:<Play size={16}/>} {loading?"Running":"Send"}</button></div><label>Headers <textarea value={headers} onChange={e=>setHeaders(e.target.value)} placeholder={'{"Accept":"application/json"}'} /></label><label>Body <textarea value={body} onChange={e=>setBody(e.target.value)} placeholder='{"example":"value"}' /></label><div className="request-footer"><button className="button button-ghost" onClick={()=>{setHeaders("");setBody("");setResult("");setMeta(null)}}><RotateCcw size={15}/> Clear</button><span className="muted small">Credentials are intentionally not persisted by this demo workspace.</span></div></section><section className="panel response-panel"><div className="panel-heading"><h2>Response</h2><div>{meta&&<span className="response-meta">{meta.status} · {meta.duration} ms</span>} {result&&<button className="icon-button" onClick={()=>navigator.clipboard.writeText(result)} aria-label="Copy response"><Copy size={16}/></button>}</div></div><pre className="response-code">{result||"Run a request to inspect the response."}</pre></section></div></div></div>
}
