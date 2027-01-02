import React from "react";
type Props={sceneId:string;frame:number;duration?:number};
const Dust:React.FC<{frame:number;count?:number}>=({frame,count=42})=><g>{Array.from({length:count},(_,i)=><circle key={i} cx={(i*173+frame*(.3+i%4*.13))%1120} cy={(i*97-frame*(.4+i%5*.1)+2100)%2000} r={2+i%4} fill="#e4c99f" opacity={.12+(i%5)*.045}/>)}</g>;
const Bird:React.FC<{x:number;y:number;s?:number;frame:number;p?:number}>=({x,y,s=1,frame,p=0})=><g transform={"translate("+(x+Math.sin(frame/37+p)*20)+" "+(y+Math.cos(frame/31+p)*14)+") scale("+s+")"}><path d={"M0 0 Q-22 "+(-28-Math.sin(frame/5+p)*17)+" -48 -12 Q-26 -4 -8 12 Q0 18 8 12 Q26 -4 48 -12 Q22 "+(-28+Math.sin(frame/5+p)*17)+" 0 0Z"} fill="#18222a" stroke="#c3b49a" strokeWidth="2"/></g>;
const Flock:React.FC<{frame:number;dense?:boolean}>=({frame,dense=false})=><g>{Array.from({length:dense?34:20},(_,i)=><Bird key={i} x={(i*149+frame*(.7+i%4*.22))%1160-40} y={260+(i*83)%650+Math.sin(frame/24+i)*28} s={.38+(i%5)*.12} frame={frame} p={i*.7}/>)}</g>;
const Elephant:React.FC<{frame:number;x?:number;y?:number;scale?:number;halted?:boolean}>=({frame,x=600,y=1220,scale=1,halted=false})=>{
 const step=halted?Math.sin(frame/18)*1.5:Math.sin(frame/7)*12,bob=halted?Math.sin(frame/19)*2:Math.sin(frame/10)*7;
 return <g transform={"translate("+x+" "+(y+bob)+") scale("+scale+")"}>
 <ellipse cy="170" rx="250" ry="42" fill="#10171a" opacity=".45"/>
 <path d="M-175 -80 Q-215 -180 -105 -230 Q40 -285 175 -190 Q245 -130 215 5 L175 110 L-145 115 Q-220 20 -175 -80Z" fill="#686e67" stroke="#d0bea0" strokeWidth="10"/>
 <path d="M-160 -155 Q-260 -230 -280 -105 Q-290 10 -205 55 Q-145 20 -155 -65Z" fill="#5b625d" stroke="#d0bea0" strokeWidth="10"/>
 <path d="M150 -165 Q235 -210 250 -110 L245 30 Q215 100 165 65Z" fill="#555a55" stroke="#b8a88b" strokeWidth="10"/>
 <path d="M205 -95 Q275 -80 265 5 Q255 90 210 100 Q180 70 205 25Z" fill="#77796f" stroke="#b8a88b" strokeWidth="8"/>
 <path d="M240 35 Q300 105 265 165 Q245 205 220 170 Q250 115 218 90" fill="none" stroke="#858579" strokeWidth="25" strokeLinecap="round"/>
 <path d="M-125 -5 Q-95 -105 -25 -95 Q15 -85 10 -20" fill="#6c6f65" stroke="#c1b294" strokeWidth="8"/>
 <circle cx="205" cy="-105" r="9" fill="#111719"/>
 <path d="M-125 80 L-135 190 L-65 190 L-55 90 M65 85 L80 190 L150 190 L155 80" fill="#4c514d" stroke="#9d927d" strokeWidth="8"/>
 <path d={"M-100 180 l"+step+" 55 M115 180 l"+(-step)+" 55"} stroke="#363d3a" strokeWidth="34" strokeLinecap="round"/>
 <path d="M-120 -175 L-10 -230 L100 -185 L80 -115 L-80 -120Z" fill="#9a6e43" stroke="#d5b183" strokeWidth="9"/>
 <path d="M-70 -190 L-55 -260 L55 -260 L75 -185" fill="#6c4c34" stroke="#d5b183" strokeWidth="8"/>
 <path d="M-160 -130 Q0 -70 175 -135" fill="none" stroke="#c7a16d" strokeWidth="10"/>
 </g>;
};
const Soldiers:React.FC<{frame:number;count?:number;scale?:number}>=({frame,count=14,scale=1})=><g>{Array.from({length:count},(_,i)=>{
 const x=40+i*82+(i%2)*15,y=1280+(i%4)*-55,step=Math.sin(frame/7+i)*7,s=scale*(.56+(i%4)*.11);
 return <g key={i} transform={"translate("+(x+Math.sin(frame/80+i)*14)+" "+y+") scale("+s+")"}>
 <ellipse cy="128" rx="34" ry="10" fill="#101519" opacity=".5"/><path d="M-25 5 L-31 90 L-12 118 L4 90 L-2 10Z" fill="#41413a" stroke="#d0b083" strokeWidth="5"/>
 <path d="M-20 0 Q-34 -36 0 -47 Q32 -35 20 0Z" fill="#292b2a" stroke="#d4b78b" strokeWidth="5"/>
 <path d={"M-15 80 L"+(-18+step)+" 135 M12 80 L"+(18-step)+" 135"} stroke="#171b1b" strokeWidth="13" strokeLinecap="round"/>
 <path d={"M20 12 L"+(26+step)+" 65"} stroke="#a18a68" strokeWidth="8"/><path d="M25 -65 L25 20" stroke="#9a7952" strokeWidth="5"/><path d="M25 -65 L75 -50 L25 -25Z" fill="#9b6b42"/>
 </g>;
})}</g>;
const Kaaba:React.FC<{frame:number;scale?:number}>=({frame,scale=1})=><g transform={"translate(540 "+(1210+Math.sin(frame/35)*3)+") scale("+scale+")"}>
 <ellipse cy="250" rx="330" ry="70" fill="#141819" opacity=".38"/>
 <path d="M-235 -150 L-40 -260 L235 -150 L35 -40Z" fill="#292b2b" stroke="#b59b70" strokeWidth="8"/>
 <path d="M-235 -150 L35 -40 L35 230 L-235 115Z" fill="#171a1b" stroke="#8c7655" strokeWidth="8"/>
 <path d="M35 -40 L235 -150 L235 115 L35 230Z" fill="#252728" stroke="#b59b70" strokeWidth="8"/>
 <path d="M-235 -80 L35 30 L235 -80 L235 -35 L35 80 L-235 -30Z" fill="#9b7849"/><path d="M-235 -30 L35 80 L235 -30" fill="none" stroke="#e0c18b" strokeWidth="8"/>
 <path d="M80 -25 L135 -55 L135 80 L80 110Z" fill="#7b5b38" stroke="#d2b17c" strokeWidth="7"/>
 </g>;
const Stones:React.FC<{frame:number}>=({frame})=><g>{Array.from({length:24},(_,i)=>{
 const x=55+(i*173)%970,y=180+((frame*(5+(i%4)*1.8)+i*121)%1420);
 return <g key={i} transform={"translate("+(x+Math.sin(frame/13+i)*22)+" "+y+") rotate("+(frame*4+i*29)+")"}><path d="M-13 -10 L4 -19 L17 -3 L9 16 L-11 12Z" fill={i%3===0?"#c7a77d":"#9c8060"} stroke="#e4c69a" strokeWidth="3"/></g>;
})}</g>;
const DryLeaves:React.FC<{frame:number}>=({frame})=><g>{Array.from({length:26},(_,i)=>{
 const x=(i*151+frame*(.5+i%3*.23))%1160-40,y=(i*89+Math.sin(frame/17+i)*55)%1450+230;
 return <g key={i} transform={"translate("+x+" "+y+") rotate("+(frame*1.4+i*31)+")"}><path d="M0 0 Q-60 -55 -38 -115 Q20 -100 32 -38 Q78 -20 52 38 Q8 28 0 0Z" fill={i%2?"#6d593b":"#927347"} stroke="#c1a174" strokeWidth="4"/><path d="M0 0 L8 -75" stroke="#d2b68b" strokeWidth="3"/></g>;
})}</g>;

const Banners:React.FC<{frame:number;count?:number}>=({frame,count=9})=><g>{Array.from({length:count},(_,i)=>{const x=35+i*126,y=1030+(i%3)*75;return <g key={i} transform={"translate("+x+" "+(y+Math.sin(frame/13+i)*5)+")"}><path d="M0 0 L0 -190" stroke="#4b4032" strokeWidth="9"/><path d={"M5 -184 Q65 "+(-165+Math.sin(frame/12+i)*13)+" 108 -145 L100 -75 Q50 -95 5 -78Z"} fill={i%2?"#8a4935":"#a17b45"} stroke="#d2b184" strokeWidth="5"/></g>})}</g>;
const Tents:React.FC<{frame:number;count?:number}>=({frame,count=5})=><g>{Array.from({length:count},(_,i)=>{const x=40+i*220,y=1390+(i%2)*45;return <g key={i} transform={"translate("+x+" "+y+")"}><path d="M-85 0 L0 -115 L92 0Z" fill={i%2?"#756044":"#594b3a"} stroke="#d0ad7b" strokeWidth="6"/><path d="M-12 0 L0 -70 L15 0Z" fill="#211f1a"/><path d="M-100 4 L100 4" stroke="#3b3024" strokeWidth="8"/></g>})}</g>;
const Palms:React.FC<{frame:number}>=({frame})=><g>{[-35,1030].map((x,i)=><g key={i} transform={"translate("+x+" "+(1420+Math.sin(frame/18+i)*3)+")"}><path d="M0 0 Q-30 -170 12 -320" stroke="#40372b" strokeWidth="24" fill="none"/>{Array.from({length:7},(_,j)=><path key={j} d={"M10 -300 Q"+(-100+j*32)+" "+(-370-j%2*18)+" "+(-150+j*48)+" -330"} stroke="#45513b" strokeWidth="19" fill="none" strokeLinecap="round"/>)}</g>)}</g>;
const RockField:React.FC<{frame:number;count?:number}>=({frame,count=38})=><g>{Array.from({length:count},(_,i)=>{const x=(i*137)%1120,y=1480+(i*71)%380;return <path key={i} d={"M"+x+" "+y+" l"+(10+i%5*5)+" -"+(8+i%4*4)+" l"+(18+i%6*4)+" 9 l-8 17 l-22 2Z"} fill={i%2?"#78634a":"#9a805e"} stroke="#c5a77e" strokeWidth="2" opacity=".7"/>})}</g>;
const SkyClouds:React.FC<{frame:number;heavy?:boolean}>=({frame,heavy=false})=><g opacity={heavy?0.5:0.32} fill={heavy?"#263541":"#eee0c4"}>{Array.from({length:heavy?7:5},(_,i)=><path key={i} d={"M"+(-100+i*210+Math.sin(frame/50+i)*22)+" "+(350+i%3*105)+" q75 -85 150 0 q75 -65 145 10 l0 65 l-300 0Z"}/>)}</g>;

const NarrativeShotDetail:React.FC<{sceneId:string;shotIndex:number;frame:number}>=({sceneId,shotIndex,frame})=>{
 const t=frame;
 const scene=sceneId;
 const detail=shotIndex%4;
 const glow=<defs><radialGradient id="shotGlow"><stop stopColor="#f8d9a2" stopOpacity=".72"/><stop offset="1" stopColor="#f8d9a2" stopOpacity="0"/></radialGradient></defs>;
 if(scene.includes("pasukan-dari-kejauhan")) return <g>
  {detail===0?<g><path d="M0 1190 Q280 1030 560 1180 T1080 1120" fill="none" stroke="#d7b17a" strokeWidth="5" opacity=".5"/><Elephant frame={t} x={560} y={1250} scale={1.42}/></g>:detail===1?<g><Soldiers frame={t} count={9} scale={1.5}/><Banners frame={t} count={7}/></g>:detail===2?<g><Elephant frame={t} x={760} y={1240} scale={1.7}/><Dust frame={t} count={70}/></g>:<g><path d="M0 1300 Q270 1170 540 1310 T1080 1270" fill="none" stroke="#e0bc8a" strokeWidth="16" opacity=".45"/><Soldiers frame={t} count={24} scale={.82}/></g>}
 </g>;
 if(scene.includes("kaabah-di-hadapan-mereka")) return <g>
  {detail===0?<g><Kaaba frame={t} scale={1.55}/><circle cx="540" cy="1060" r="500" fill="url(#shotGlow)" opacity=".28"/></g>:detail===1?<g><path d="M0 760 L1080 760 M0 820 L1080 820" stroke="#c5a477" strokeWidth="8" opacity=".3"/><Kaaba frame={t} scale={.9}/><Palms frame={t}/></g>:<g><Kaaba frame={t} scale={1.28}/><Dust frame={t} count={26}/></g>}
 </g>;
 if(scene.includes("ambisi-abrahah")) return <g>
  {detail===0?<g><path d="M130 1120 L130 720 L540 500 L950 720 L950 1120Z" fill="#332d29" stroke="#d0ad7b" strokeWidth="14"/><path d="M420 1120 L420 890 Q540 700 660 890 L660 1120Z" fill="#101619"/><circle cx="540" cy="600" r="170" fill="url(#shotGlow)" opacity=".25"/></g>:detail===1?<g><path d="M480 1060 L465 1320 L620 1320 L600 1060Z" fill="#161a1b"/><circle cx="540" cy="965" r="88" fill="#111719"/><path d="M450 1010 L350 1190 M590 1010 L710 1190" stroke="#15191b" strokeWidth="42" strokeLinecap="round"/><path d="M280 780 L800 780" stroke="#d2b184" strokeWidth="8" opacity=".55"/></g>:detail===2?<g><path d="M260 980 L820 980 L820 1100 L260 1100Z" fill="#6a5138" stroke="#d8b47e" strokeWidth="8"/><path d="M330 930 L750 930" stroke="#e6c994" strokeWidth="6"/><path d="M540 925 L540 1080" stroke="#d8b47e" strokeWidth="5"/><circle cx="540" cy="920" r="130" fill="url(#shotGlow)" opacity=".18"/></g>:<g><Banners frame={t} count={11}/><Dust frame={t} count={35}/></g>}
 </g>;
 if(scene.includes("pasukan-dikerahkan")||scene.includes("perjalanan-menuju-makkah")) return <g>
  {detail===0?<g><Soldiers frame={t} count={24} scale={1.25}/><Banners frame={t} count={12}/></g>:detail===1?<g><Elephant frame={t} x={560} y={1280} scale={1.55}/><Soldiers frame={t} count={10} scale={.7}/></g>:detail===2?<g><path d="M0 1410 Q250 1270 540 1400 T1080 1360" fill="none" stroke="#e2c18f" strokeWidth="24" opacity=".55"/><Elephant frame={t} x={790} y={1220} scale={1.15}/><Dust frame={t} count={78}/></g>:<g><Banners frame={t} count={15}/><Soldiers frame={t} count={18} scale={.9}/></g>}
 </g>;
 if(scene.includes("lembah-dalam-ancaman")) return <g>{detail===0?<Kaaba frame={t} scale={1.28}/>:detail===1?<g><Soldiers frame={t} count={25} scale={1.2}/><Elephant frame={t} x={820} y={1230} scale={1.1}/></g>:<g><path d="M0 880 Q260 700 540 870 T1080 820" stroke="#17232d" strokeWidth="120" fill="none" opacity=".65"/><Kaaba frame={t} scale={.82}/></g>}</g>;
 if(scene.includes("rencana-yang-sia-sia")) return <g>{detail===0?<Elephant frame={t} x={550} y={1250} scale={1.65} halted/>:detail===1?<g><Elephant frame={t} x={790} y={1270} scale={1.25} halted/><Soldiers frame={t} count={12}/></g>:detail===2?<g><path d="M540 1050 Q460 900 400 820 M540 1050 Q620 900 690 820" stroke="#b9a17e" strokeWidth="18" fill="none"/><Elephant frame={t} x={540} y={1260} scale={1.2} halted/></g>:<g><Banners frame={t} count={9}/><Dust frame={t} count={55}/></g>}</g>;
 if(scene.includes("burung-berbondong")) return <g>{detail===0?<Flock frame={t} dense/>:detail===1?<g><Flock frame={t} dense/><path d="M0 500 Q540 280 1080 500" stroke="#d6d5c9" strokeWidth="4" fill="none" opacity=".5"/></g>:detail===2?<g>{Array.from({length:16},(_,i)=><Bird key={i} x={160+(i%4)*250} y={260+Math.floor(i/4)*155} s={1.05} frame={t} p={i}/>)}</g>:<g><Flock frame={t} dense/><Soldiers frame={t} count={15} scale={.8}/></g>}</g>;
 if(scene.includes("batu-dari-sijjil")) return <g>{detail===0?<Stones frame={t}/>:detail===1?<g><Flock frame={t} dense/><Stones frame={t}/></g>:detail===2?<g>{Array.from({length:12},(_,i)=><g key={i} transform={"translate("+(100+i*78)+" "+(250+(i%3)*100)+") rotate("+(t*5+i*24)+")"}><path d="M-22 -15 L8 -30 L28 0 L9 28 L-18 20Z" fill="#c6a47a" stroke="#f1d4a4" strokeWidth="5"/></g>)}</g>:<g><Stones frame={t}/><Dust frame={t} count={90}/></g>}</g>;
 if(scene.includes("pasukan-porak-poranda")) return <g>{detail===0?<g><Soldiers frame={t} count={25} scale={1.25}/><Dust frame={t} count={90}/></g>:detail===1?<g><Banners frame={t} count={13}/><RockField frame={t} count={60}/></g>:<g><path d="M80 1410 L270 1270 L440 1410 M650 1400 L830 1240 L1020 1400" stroke="#8b765a" strokeWidth="18" fill="none"/><Dust frame={t} count={110}/></g>}</g>;
 if(scene.includes("seperti-daun-dimakan")) return <g>{detail===0?<DryLeaves frame={t}/>:detail===1?<g>{Array.from({length:14},(_,i)=><path key={i} d={"M"+(120+i*62)+" "+(700+(i%3)*130)+" q-60 -90 -18 -170 q65 24 18 170Z"} fill="#725a38" stroke="#c5a477" strokeWidth="4" opacity=".85"/>)}</g>:<g><DryLeaves frame={t}/><Dust frame={t} count={45}/></g>}</g>;
 return <g>{detail===0?<Kaaba frame={t} scale={1.25}/>:detail===1?<g><Palms frame={t}/><Kaaba frame={t} scale={.92}/></g>:<g><circle cx="780" cy="450" r="360" fill="url(#shotGlow)" opacity=".4"/><Kaaba frame={t} scale={1.08}/></g>}</g>;
};

export const BatuDariLangitArtwork:React.FC<Props>=({sceneId,frame,duration})=>{
 const opening=sceneId.includes("pasukan-dari-kejauhan"),elephantScene=sceneId.includes("kekuatan-gajah"),mecca=sceneId.includes("makkah-dan-kaabah")||sceneId.includes("kaabah-di-hadapan-mereka"),abrahah=sceneId.includes("ambisi-abrahah"),march=sceneId.includes("perjalanan-menuju-makkah")||sceneId.includes("pasukan-dikerahkan"),threat=sceneId.includes("lembah-dalam-ancaman"),halted=sceneId.includes("rencana-yang-sia-sia"),birds=sceneId.includes("burung-berbondong"),stones=sceneId.includes("batu-dari-sijjil"),aftermath=sceneId.includes("pasukan-porak-poranda"),leaves=sceneId.includes("seperti-daun-dimakan"),dawn=sceneId.includes("kekuasaan-allah");
 const shotPlans:Record<string,{at:number;transform:string}[]> = {
  "scene-01-pasukan-dari-kejauhan":[
   {at:0,transform:"translate(0,-220) scale(.92)"},
   {at:.28,transform:"translate(-105,-270) scale(1.08)"},
   {at:.62,transform:"translate(95,-330) scale(1.2)"},
   {at:.84,transform:"translate(0,-245) scale(1.02)"}
  ],
  "scene-02-kaabah-di-hadapan-mereka":[
   {at:0,transform:"translate(0,-210) scale(.9)"},
   {at:.38,transform:"translate(-100,-315) scale(1.18)"},
   {at:.72,transform:"translate(70,-285) scale(1.12)"}
  ],
  "scene-03-ambisi-abrahah":[
   {at:0,transform:"translate(0,-180) scale(.9)"},
   {at:.34,transform:"translate(105,-260) scale(1.12)"},
   {at:.68,transform:"translate(-85,-310) scale(1.2)"},
   {at:.88,transform:"translate(0,-230) scale(1)"}
  ],
  "scene-04-pasukan-dikerahkan":[
   {at:0,transform:"translate(0,-245) scale(.94)"},
   {at:.32,transform:"translate(-130,-300) scale(1.14)"},
   {at:.7,transform:"translate(110,-340) scale(1.22)"}
  ],
  "scene-05-perjalanan-menuju-makkah":[
   {at:0,transform:"translate(-100,-220) scale(.92)"},
   {at:.24,transform:"translate(80,-285) scale(1.08)"},
   {at:.52,transform:"translate(-55,-345) scale(1.2)"},
   {at:.8,transform:"translate(100,-255) scale(1.05)"}
  ],
  "scene-06-lembah-dalam-ancaman":[
   {at:0,transform:"translate(0,-200) scale(.9)"},
   {at:.4,transform:"translate(-110,-290) scale(1.12)"},
   {at:.76,transform:"translate(80,-330) scale(1.2)"}
  ],
  "scene-07-rencana-yang-sia-sia":[
   {at:0,transform:"translate(0,-220) scale(.92)"},
   {at:.3,transform:"translate(100,-300) scale(1.16)"},
   {at:.62,transform:"translate(-80,-330) scale(1.2)"},
   {at:.86,transform:"translate(0,-250) scale(1.02)"}
  ],
  "scene-08-burung-berbondong":[
   {at:0,transform:"translate(0,-100) scale(.88)"},
   {at:.26,transform:"translate(-95,-210) scale(1.08)"},
   {at:.55,transform:"translate(90,-270) scale(1.16)"},
   {at:.82,transform:"translate(0,-170) scale(1)"}
  ],
  "scene-09-batu-dari-sijjil":[
   {at:0,transform:"translate(0,-170) scale(.9)"},
   {at:.22,transform:"translate(-90,-260) scale(1.12)"},
   {at:.48,transform:"translate(75,-335) scale(1.2)"},
   {at:.76,transform:"translate(-35,-280) scale(1.13)"}
  ],
  "scene-10-pasukan-porak-poranda":[
   {at:0,transform:"translate(0,-220) scale(.9)"},
   {at:.34,transform:"translate(-105,-300) scale(1.14)"},
   {at:.7,transform:"translate(90,-330) scale(1.2)"}
  ],
  "scene-11-seperti-daun-dimakan":[
   {at:0,transform:"translate(0,-180) scale(.92)"},
   {at:.42,transform:"translate(-100,-270) scale(1.12)"},
   {at:.78,transform:"translate(80,-300) scale(1.16)"}
  ],
  "scene-12-kekuasaan-allah":[
   {at:0,transform:"translate(0,-210) scale(.9)"},
   {at:.38,transform:"translate(95,-280) scale(1.08)"},
   {at:.72,transform:"translate(-65,-320) scale(1.14)"}
  ]
 };
 const durationFrames=Math.max(1,duration??150);
 const plan=shotPlans[sceneId]??[{at:0,transform:"translate(0,-260) scale(1)"}];
 const progress=frame/durationFrames;
 let shot=plan[0];
 for(const candidate of plan){if(progress>=candidate.at)shot=candidate;else break;}
 const shotIndex=Math.max(0,plan.indexOf(shot));
 const shotTransform=shot.transform;
 const calm=mecca||dawn||leaves,skyTop=calm?"#87969a":abrahah?"#5b4b43":birds||stones||aftermath?"#263e50":"#526879",skyBottom=calm?"#e8bd87":abrahah?"#b17d54":"#b18b65";
 return <svg viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice" style={{width:"100%",height:"100%",display:"block"}}>
 <defs><linearGradient id="filSky" x2="0" y2="1"><stop stopColor={skyTop}/><stop offset=".58" stopColor={skyBottom}/><stop offset="1" stopColor="#242522"/></linearGradient><linearGradient id="filGround" x2="0" y2="1"><stop stopColor="#c5a477"/><stop offset="1" stopColor="#66503a"/></linearGradient><radialGradient id="filSun"><stop stopColor="#ffe0a5" stopOpacity=".8"/><stop offset="1" stopColor="#e9b878" stopOpacity="0"/></radialGradient><linearGradient id="filWall" x2="0" y2="1"><stop stopColor="#8e7150"/><stop offset="1" stopColor="#3e342a"/></linearGradient></defs>
 <rect width="1080" height="1920" fill="url(#filSky)"/><g style={{filter:"saturate(1.2) contrast(1.14) brightness(1.1)"}}><g transform={shotTransform}><circle cx={dawn?780:abrahah?300:850} cy={dawn?450:abrahah?500:600} r="390" fill="url(#filSun)" opacity={birds||stones||aftermath ? .35 : .85}/>
 <g opacity=".48"><path d="M-50 930 L130 680 300 820 480 620 660 830 820 650 1100 850 L1100 1550 -50 1550Z" fill="#293033"/><path d="M-50 1110 L180 870 330 1030 520 820 700 1010 890 800 1120 1030 L1120 1600 -50 1600Z" fill="#3b403d"/></g>
 <path d="M0 1450 Q260 1340 540 1435 T1080 1390 L1080 1920 0 1920Z" fill="url(#filGround)"/>
 {opening?<g><SkyClouds frame={frame}/><Soldiers frame={frame} count={22} scale={1.15}/><Elephant frame={frame} x={590} y={1170} scale={1.05}/><Banners frame={frame} count={12}/><Tents frame={frame} count={4}/><RockField frame={frame}/><Dust frame={frame} count={58}/></g>:null}
 {elephantScene?<g><Elephant frame={frame} x={560} y={1190} scale={1.55}/><Soldiers frame={frame} count={11} scale={.75}/><Banners frame={frame} count={6}/><Tents frame={frame} count={3}/><Dust frame={frame}/></g>:null}
 {mecca?<g><SkyClouds frame={frame}/><Palms frame={frame}/><Kaaba frame={frame} scale={1.12}/>{[0,1,2,3,4,5].map(i=><g key={i} transform={"translate("+(80+i*190)+" "+(1410+(i%2)*35)+")"}><path d="M-70 0 L-60 -95 L0 -135 L65 -95 L70 0Z" fill="#62513f" stroke="#a98a64" strokeWidth="6"/><path d="M-20 0 L-20 -60 Q0 -90 20 -60 L20 0Z" fill="#282522"/></g>)}<Dust frame={frame} count={18}/></g>:null}
 {abrahah?<g><SkyClouds frame={frame} heavy/><Banners frame={frame} count={8}/><path d="M90 1190 L90 750 L250 640 L410 750 L410 1190Z" fill="url(#filWall)" stroke="#c0a078" strokeWidth="12"/><path d="M410 1190 L410 750 L600 640 L790 750 L790 1190Z" fill="#594737" stroke="#b28c63" strokeWidth="12"/><path d="M790 1190 L790 750 L940 650 L1080 750 L1080 1190Z" fill="#4d4035" stroke="#b28c63" strokeWidth="12"/><path d="M185 750 L250 540 L315 750 M510 750 L600 510 L690 750 M855 750 L940 530 L1020 750" fill="#302c2a" stroke="#c2a078" strokeWidth="12"/><path d="M480 1120 L480 860 Q600 730 720 860 L720 1120Z" fill="#171b1c"/><g transform={"translate(600 "+(1000+Math.sin(frame/18)*3)+")"}><path d="M-55 0 L-75 155 L75 155 L55 0Z" fill="#171b1d"/><path d="M-50 -20 Q0 -120 50 -20Z" fill="#111619"/><path d="M-90 20 L-150 120 M90 20 L150 120" stroke="#191e20" strokeWidth="28"/></g><Dust frame={frame} count={24}/></g>:null}
 {march?<g><SkyClouds frame={frame}/><Elephant frame={frame} x={780} y={1220} scale={.9}/><Soldiers frame={frame} count={27} scale={1.12}/><Banners frame={frame} count={14}/><Tents frame={frame} count={5}/><RockField frame={frame}/><Dust frame={frame} count={64}/></g>:null}
 {threat?<g><SkyClouds frame={frame} heavy/><Palms frame={frame}/><Kaaba frame={frame} scale={.68}/><Soldiers frame={frame} count={22} scale={.88}/><Elephant frame={frame} x={820} y={1320} scale={.72}/><path d="M0 780 Q220 650 420 790 T850 730 T1150 800 L1150 1060 L0 1060Z" fill="#151e25" opacity=".7"/><Dust frame={frame} count={55}/></g>:null}
 {halted?<g><SkyClouds frame={frame} heavy/><Elephant frame={frame} x={570} y={1240} scale={1.15} halted/><Soldiers frame={frame} count={18} scale={.9}/><Banners frame={frame} count={8}/><path d="M0 680 Q260 530 520 660 T1080 620" fill="#1b2832" opacity=".68"/><Dust frame={frame} count={30}/></g>:null}
 {birds?<g><Soldiers frame={frame} count={12} scale={.6}/><Flock frame={frame} dense/><path d="M0 620 Q260 420 520 600 T1080 520 L1080 800 L0 800Z" fill="#17212a" opacity=".35"/><Dust frame={frame} count={22}/></g>:null}
 {stones?<g><SkyClouds frame={frame} heavy/><Flock frame={frame} dense/><Soldiers frame={frame} count={18} scale={.75}/><Stones frame={frame}/><RockField frame={frame} count={48}/><path d="M0 1470 Q220 1380 420 1460 T850 1430 T1080 1460" stroke="#e1c49a" strokeWidth="12" fill="none" opacity=".32"/><Dust frame={frame} count={70}/></g>:null}
 {aftermath?<g><SkyClouds frame={frame} heavy/><Soldiers frame={frame} count={24} scale={.92}/><Banners frame={frame} count={11}/><RockField frame={frame} count={52}/><path d="M70 1490 L150 1430 L230 1490 L230 1540 L70 1540Z M760 1450 L830 1380 L920 1450 L920 1510 L760 1510Z" fill="#39342e" stroke="#ad916b" strokeWidth="8"/><path d="M200 1260 L220 990 M880 1290 L900 1000" stroke="#a1845e" strokeWidth="9"/><Dust frame={frame} count={90}/></g>:null}
 {leaves?<g><SkyClouds frame={frame}/><DryLeaves frame={frame}/><RockField frame={frame} count={20}/><Dust frame={frame} count={20}/></g>:null}
 {dawn?<g><SkyClouds frame={frame}/><Palms frame={frame}/><Kaaba frame={frame} scale={1.02}/><path d="M0 500 L300 1500 M180 500 L430 1500 M850 500 L650 1500 M1050 500 L790 1500" stroke="#f5d6a0" strokeWidth="34" opacity=".09"/><circle cx="780" cy="450" r="230" fill="url(#filSun)" opacity=".65"/><Dust frame={frame} count={25}/></g>:null}
 <NarrativeShotDetail sceneId={sceneId} shotIndex={shotIndex} frame={frame}/></g></g><rect width="1080" height="1920" fill="none" stroke="#e7d5b5" strokeOpacity=".18" strokeWidth="18"/>
 </svg>;
};
