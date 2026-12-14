"use client";

import {useEffect,useRef,useState} from "react";

type Atom={atomic_number:number;charge:number;xyz:number[]};
type Vec3={x:number;y:number;z:number};
type Volume={data:Float32Array;size:{x:number;y:number;z:number};origin:Vec3;unit:Vec3};
type ParsedCube={size:{x:number;y:number;z:number};origin:Vec3;unit:Vec3;orbitalIds:number[];fields:Float32Array[]};
type ViewerHandle={addIsosurface:(data:unknown,spec:Record<string,unknown>)=>unknown;removeAllShapes:()=>void;render:()=>void;zoomTo:()=>void;addModel:(data:string,format:string)=>{setStyle:(sel:Record<string,unknown>,style:Record<string,unknown>)=>void};pngURI?:()=>string;resize:()=>void;clear:()=>void};
type Lib={createViewer:(element:HTMLElement,options:Record<string,unknown>)=>ViewerHandle;VolumeData:new(data:string,format:string)=>Volume};
const BOHR_TO_ANGSTROM=0.529177210903;

function parseGaussianCube(text:string):ParsedCube{
 const lines=text.replace(/\r/g,"").split("\n");
 if(lines.length<7)throw new Error("Cube file is too short to contain its header.");
 const number=(s:string)=>Number(s.replace(/[dD]/g,"E"));
 const fields=(line:string)=>line.trim().split(/\s+/).filter(Boolean);
 const atomHeader=fields(lines[2]);const signedAtoms=Number.parseInt(atomHeader[0],10);
 if(!Number.isFinite(signedAtoms))throw new Error("Cube header has an invalid atom count.");
 const origin=atomHeader.slice(1,4).map(number);
 if(origin.length!==3||origin.some(x=>!Number.isFinite(x)))throw new Error("Cube header has an invalid origin.");
 const axes=lines.slice(3,6).map(line=>{const v=fields(line);return {count:Math.abs(Number.parseInt(v[0],10)),vector:v.slice(1,4).map(number)};});
 if(axes.some(a=>!Number.isInteger(a.count)||a.count<1||a.vector.length!==3||a.vector.some(x=>!Number.isFinite(x))))throw new Error("Cube header has invalid grid dimensions or axis vectors.");
 const [ax,ay,az]=axes;
 const offAxis=Math.abs(ax.vector[1])+Math.abs(ax.vector[2])+Math.abs(ay.vector[0])+Math.abs(ay.vector[2])+Math.abs(az.vector[0])+Math.abs(az.vector[1]);
 if(offAxis>1e-7)throw new Error("This cube uses rotated/non-axis-aligned grid vectors. The current viewer supports axis-aligned grids only.");
 const atomCount=Math.abs(signedAtoms);let dataStart=6+atomCount;
 if(lines.length<=dataStart)throw new Error("Cube file is missing atom coordinates or scalar data.");
 let orbitalIds=[0];
 if(signedAtoms<0){
  const headerTokens:number[]=[];
  while(dataStart<lines.length&&headerTokens.length===0) {
   const t=fields(lines[dataStart]).map(Number);
   if(t.length&&t.every(Number.isFinite)){headerTokens.push(...t);dataStart++;}
   else break;
  }
  const count=headerTokens[0];
  if(!Number.isInteger(count)||count<1)throw new Error("Cube orbital dataset header is malformed.");
  while(headerTokens.length< count+1 && dataStart<lines.length){
   const t=fields(lines[dataStart]).map(Number);
   if(!t.length||t.some(n=>!Number.isFinite(n)))throw new Error("Cube orbital ID list is malformed.");
   headerTokens.push(...t);dataStart++;
  }
  if(headerTokens.length<count+1)throw new Error("Cube orbital header is incomplete.");
  orbitalIds=headerTokens.slice(1,count+1).map(n=>Math.trunc(n));
 }
 const expected=ax.count*ay.count*az.count;
 const scalarTokens=lines.slice(dataStart).join(" ").trim().split(/\s+/).filter(Boolean);
 const required=expected*orbitalIds.length;
 if(scalarTokens.length!==required)throw new Error(`Cube grid expects ${required.toLocaleString()} scalar values for ${orbitalIds.length} dataset(s), but found ${scalarTokens.length.toLocaleString()}.`);
 const fieldsByOrbital=orbitalIds.map(()=>new Float32Array(expected));
 for(let i=0;i<expected;i++)for(let j=0;j<orbitalIds.length;j++){
  const value=number(scalarTokens[i*orbitalIds.length+j]);
  if(!Number.isFinite(value))throw new Error(`Cube scalar data contains an invalid number near grid point ${i+1}.`);
  fieldsByOrbital[j][i]=value;
 }
 return {size:{x:ax.count,y:ay.count,z:az.count},origin:{x:origin[0]*BOHR_TO_ANGSTROM,y:origin[1]*BOHR_TO_ANGSTROM,z:origin[2]*BOHR_TO_ANGSTROM},unit:{x:ax.vector[0]*BOHR_TO_ANGSTROM,y:ay.vector[1]*BOHR_TO_ANGSTROM,z:az.vector[2]*BOHR_TO_ANGSTROM},orbitalIds,fields:fieldsByOrbital};
}

export default function OrbitalViewer({cubeText,atoms,filename}:{cubeText:string;atoms:Atom[];filename:string}){
 const host=useRef<HTMLDivElement>(null);const viewer=useRef<ViewerHandle|null>(null);const volume=useRef<Volume|null>(null);const parsed=useRef<ParsedCube|null>(null);
 const [threshold,setThreshold]=useState(0.02);const [maxAbs,setMaxAbs]=useState(0.1);const [error,setError]=useState("");const [ready,setReady]=useState(false);const [busy,setBusy]=useState(true);const [selectedOrbital,setSelectedOrbital]=useState("0");const [orbitalIds,setOrbitalIds]=useState<number[]>([]);
 useEffect(()=>{
  let cancelled=false;
  async function init(){
   setBusy(true);setError("");setReady(false);
   try{
    const loaded=await import("3dmol/build/3Dmol.js") as unknown as Lib;
    if(cancelled||!host.current)return;
    const p=parseGaussianCube(cubeText);parsed.current=p;setOrbitalIds(p.orbitalIds);
    const chosen=0;const vol=new loaded.VolumeData("","unsupported");vol.size=p.size;vol.origin=p.origin;vol.unit=p.unit;vol.data=p.fields[chosen];
    const v=loaded.createViewer(host.current,{backgroundColor:"#ffffff",antialias:true});
    const element=(z:number)=>({1:"H",6:"C",7:"N",8:"O",9:"F",15:"P",16:"S",17:"Cl",35:"Br",53:"I"} as Record<number,string>)[z]||"X";
    const xyz=[String(atoms.length),filename,...atoms.map(a=>`${element(a.atomic_number)} ${a.xyz.map(n=>(Number(n)*BOHR_TO_ANGSTROM).toFixed(6)).join(" ")}`)].join("\n");
    const model=v.addModel(xyz,"xyz");model.setStyle({}, {stick:{radius:0.16},sphere:{scale:0.24}});
    viewer.current=v;volume.current=vol;setSelectedOrbital(String(chosen));
    const largest=vol.data.reduce((m,n)=>Math.max(m,Math.abs(n)),0);setMaxAbs(largest);setThreshold(Math.max(largest*0.025,largest/100000));
    v.zoomTo();v.render();setReady(true);
   }catch(e){if(!cancelled)setError(e instanceof Error?e.message:String(e));}
   finally{if(!cancelled)setBusy(false);}
  }
  init();return ()=>{cancelled=true;try{viewer.current?.clear();}catch{}viewer.current=null;volume.current=null;parsed.current=null;};
 },[cubeText,atoms,filename]);

 useEffect(()=>{
  const v=viewer.current;const p=parsed.current;const loadedOrbital=Number(selectedOrbital);
  if(!ready||!v||!p||!Number.isInteger(loadedOrbital)||!p.fields[loadedOrbital])return;
  try{
   const libVolume=volume.current;if(!libVolume)return;
   libVolume.data=p.fields[loadedOrbital];
   const largest=libVolume.data.reduce((m,n)=>Math.max(m,Math.abs(n)),0);setMaxAbs(largest);setThreshold(Math.max(largest*0.025,largest/100000));
   v.removeAllShapes();const value=Math.max(largest*0.025,largest/100000);
   v.addIsosurface(libVolume,{isoval:value,color:"#2563eb",opacity:0.82,alpha:0.82,smoothness:3});v.addIsosurface(libVolume,{isoval:-value,color:"#ef4444",opacity:0.82,alpha:0.82,smoothness:3});v.zoomTo();v.render();
  }catch(e){console.error("Could not render cube isosurface:",e);}
 },[selectedOrbital,ready]);

 useEffect(()=>{
  const v=viewer.current;const vol=volume.current;if(!ready||!v||!vol)return;
  try{v.removeAllShapes();const value=Math.max(Number(threshold),maxAbs/1000000);v.addIsosurface(vol,{isoval:value,color:"#2563eb",opacity:0.82,alpha:0.82,smoothness:3});v.addIsosurface(vol,{isoval:-value,color:"#ef4444",opacity:0.82,alpha:0.82,smoothness:3});v.zoomTo();v.render();}
  catch(e){console.error("Could not render cube isosurface:",e);}
 },[threshold,ready,maxAbs]);

 function saveImage(){try{const uri=viewer.current?.pngURI?.();if(!uri){setError("Image export is not available in this browser.");return;}const a=document.createElement("a");a.href=uri;a.download=filename.replace(/\.cube$/i,"")+"_orbital_"+selectedOrbital+".png";a.click();}catch(e){setError(e instanceof Error?e.message:String(e));}}
 function reset(){viewer.current?.zoomTo();viewer.current?.render();}
 return <div className="mt-4 space-y-3">
  {orbitalIds.length>1&&<label className="block text-sm font-medium text-slate-700">Orbital dataset<select value={selectedOrbital} onChange={e=>setSelectedOrbital(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm">{orbitalIds.map((id,index)=><option key={index} value={index}>Orbital {id}</option>)}</select><span className="mt-1 block text-xs font-normal text-slate-500">Choose which orbital dataset to display from this multi-orbital cube.</span></label>}
  <div className="relative overflow-hidden rounded-xl border border-slate-700 bg-slate-950">
   <div ref={host} className="h-[460px] w-full" />
   {busy&&<div className="absolute inset-0 flex items-center justify-center bg-slate-950/90 text-sm text-white">Loading volumetric data and building orbital isosurfaces…</div>}
   {error&&<div className="absolute inset-x-3 top-3 rounded-lg bg-red-950/95 p-3 text-sm text-red-100">{error}</div>}
   {ready&&<div className="absolute bottom-3 left-3 flex flex-wrap gap-3 rounded-lg bg-slate-900/90 px-3 py-2 text-xs text-white"><span><b className="text-blue-400">Blue</b> positive phase (+)</span><span><b className="text-red-400">Red</b> negative phase (−)</span><span>Drag to rotate · Scroll to zoom</span></div>}
  </div>
  <div className="grid gap-3 sm:grid-cols-[1fr_auto_auto] sm:items-end">
   <label className="block text-sm font-medium text-slate-700">Isovalue magnitude <span className="font-normal text-slate-500">({threshold.toExponential(3)})</span><input type="range" min={Math.max(maxAbs/100000,1e-8)} max={Math.max(maxAbs*0.8,1e-7)} step={Math.max(maxAbs/1000,1e-8)} value={Math.min(threshold,Math.max(maxAbs*0.8,1e-7))} onChange={e=>setThreshold(Number(e.target.value))} className="mt-2 w-full accent-teal-700" disabled={!ready}/></label>
   <button type="button" onClick={reset} disabled={!ready} className="rounded-lg border px-4 py-2 text-sm font-semibold disabled:opacity-40">Reset view</button>
   <button type="button" onClick={saveImage} disabled={!ready} className="rounded-lg bg-teal-800 px-4 py-2 text-sm font-semibold text-white disabled:opacity-40">Export PNG</button>
  </div>
  <p className="text-xs leading-5 text-slate-500">The viewer can display an individual orbital dataset from a multi-orbital Gaussian cube. Blue and red indicate opposite signs of the selected scalar field; they are not universal atom or charge colours. Confirm cube provenance and orbital identity from the Gaussian generation record.</p>
 </div>;
}
