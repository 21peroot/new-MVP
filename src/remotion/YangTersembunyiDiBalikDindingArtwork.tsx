import React from "react";

type Props = { sceneId: string; frame: number };

const Traveler: React.FC<{x:number;y:number;scale?:number;frame:number;gesture?:boolean}> = ({x,y,scale=1,frame,gesture=false}) => {
 const step=Math.sin(frame/6)*7;
 return <g transform={`translate(${x} ${y+Math.sin(frame/13)*2}) scale(${scale})`}>
  <ellipse cy="8" rx="45" ry="13" fill="#080d12" opacity=".45"/>
  <path d={`M-28 -95 Q-43 -52 -50 12 L-62 145 Q0 165 62 145 L50 12 Q43 -52 28 -95Z`} fill="#272523" stroke="#9b8060" strokeWidth="5"/>
  <path d="M-31 -98 Q-39 -150 0 -157 Q39 -150 31 -98 L42 -70 Q0 -45 -42 -70Z" fill="#191918" stroke="#a18a6b" strokeWidth="5"/>
  <path d={`M-34 -54 Q-65 -20 ${-70+step} 30`} stroke="#9b8060" strokeWidth="15" fill="none" strokeLinecap="round"/>
  {gesture?<g transform={`rotate(${Math.sin(frame/8)*8} 34 -55)`}><path d="M34 -55 Q65 -88 75 -130" stroke="#a18a6b" strokeWidth="15" fill="none" strokeLinecap="round"/><path d="M75 -130 l-8 -19 m8 19 l15 -15" stroke="#b79a72" strokeWidth="7" fill="none" strokeLinecap="round"/></g>:<path d={`M34 -55 Q62 -22 ${70-step} 28`} stroke="#9b8060" strokeWidth="15" fill="none" strokeLinecap="round"/>}
  <path d={`M-24 140 L${-32+step} 190 M24 140 L${32-step} 190`} stroke="#171a1b" strokeWidth="20" strokeLinecap="round"/>
 </g>
};

const Wall: React.FC<{frame:number;fixed:boolean;repair?:boolean}> = ({frame,fixed,repair=false}) => {
 const settle=repair?Math.min(1,frame/190):0;
 const lean=fixed?0:7+Math.sin(frame/18)*.5;
 return <g transform={`translate(0 ${settle*12}) rotate(${lean*(1-settle)} 550 1170)`}>
  <path d="M115 870 L970 870 L950 1470 L130 1470Z" fill="#54483a" stroke="#b99a70" strokeWidth="13"/>
  {Array.from({length:6},(_,r)=>Array.from({length:5},(_,c)=>{
   const x=150+c*160+(r%2)*70,y=900+r*92;
   const gap=repair&&frame<110&&r===2&&c===2?Math.sin(frame/5)*13:0;
   return <g key={r+"-"+c} transform={`translate(${gap} 0)`}><path d={`M${x} ${y} l145 0 0 78 -145 0Z`} fill={["#74614b","#887258","#665744"][((r+c)%3)]} stroke="#382f29" strokeWidth="7"/><path d={`M${x+12} ${y+12} l105 0`} stroke="#c1a27b" strokeWidth="4" opacity=".25"/></g>;
  })) }
  <path d="M420 950 l-15 115 24 45 -18 110" stroke="#251f1b" strokeWidth="7" fill="none" opacity={fixed ? .12 : .8}/>
  <path d="M700 1130 l-24 75 18 58 -20 90" stroke="#241e1a" strokeWidth="6" fill="none" opacity={fixed ? .1 : .75}/>
 </g>;
};

export const WallStoryArtwork: React.FC<Props> = ({sceneId,frame}) => {
 const town=sceneId.includes("kota");
 const leaning=sceneId.includes("miring") && !sceneId.includes("retakan");
 const crack=sceneId.includes("retakan");
 const repair=sceneId.includes("memperbaiki");
 const repairDetail=sceneId.includes("memperbaiki-batu");
 const refusal=sceneId.includes("menolak");
 const question=sceneId.includes("pertanyaan");
 const secret=sceneId.includes("rahasia");
 const ending=sceneId.includes("rahmat") && !sceneId.includes("hikmah");
 const finale=sceneId.includes("hikmah");
 const fixed=question||secret||ending||finale;
 const dusk= !ending && !finale;
 return <svg viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice" style={{width:"100%",height:"100%",display:"block"}}>
 <defs>
  <linearGradient id="wallSky" x2="0" y2="1"><stop stopColor={dusk?"#172737":"#66817c"}/><stop offset=".58" stopColor={dusk?"#806d5c":"#d9b98c"}/><stop offset="1" stopColor={dusk?"#302c2a":"#9b8c72"}/></linearGradient>
  <linearGradient id="wallGround" x2="0" y2="1"><stop stopColor="#75634e"/><stop offset="1" stopColor="#292a29"/></linearGradient>
  <radialGradient id="wallLight"><stop stopColor="#f4d8a5" stopOpacity=".65"/><stop offset="1" stopColor="#e7c18d" stopOpacity="0"/></radialGradient>
 </defs>
 <rect width="1080" height="1920" fill="url(#wallSky)"/>
 <circle cx={ending?760:850} cy={ending?430:650} r="330" fill="url(#wallLight)" opacity={ending ? .9 : .42}/>
 <path d="M0 800 L130 680 250 790 390 650 520 810 690 670 850 790 1080 650 1080 1450 0 1450Z" fill="#2e3332" opacity=".48"/>
 <path d="M0 1460 Q260 1380 520 1450 T1080 1400 L1080 1920 0 1920Z" fill="url(#wallGround)"/>
 {town?<g>
  {[0,1,2,3,4].map(i=><g key={i} transform={`translate(${-80+i*250} 0)`}><path d="M0 1050 L0 720 190 650 380 720 380 1120Z" fill="#665442" stroke="#b1946e" strokeWidth="9"/><path d="M130 1120 L130 900 Q190 830 250 900 L250 1120Z" fill="#201f1c"/><path d="M-10 720 L190 580 390 720Z" fill="#41372e"/></g>)}
  <Traveler x={350} y={1370} frame={frame} scale={1.05}/><Traveler x={540} y={1380} frame={frame+13} scale={.9}/>
  <g transform={`translate(850 1310) rotate(${refusal ? -8 + Math.sin(frame/7)*2 : Math.sin(frame/8)*3} 60 0)`}><rect x="-60" y="-160" width="120" height="200" fill="#30251d" stroke="#a88961" strokeWidth="8"/><path d="M0 -150 V30" stroke="#c3a477" strokeWidth="5"/></g>
 </g>:null}
 {leaning||crack||repair||question?<>
  <Wall frame={frame} fixed={fixed} repair={repair}/>
  {leaning?<><Traveler x={250} y={1450} frame={frame} scale={.65}/><Traveler x={400} y={1470} frame={frame+8} scale={.62}/>{[0,1,2,3,4].map(i=><circle key={i} cx={160+i*170} cy={1450+(i%2)*35} r={4+i%3*2} fill="#c9ad83" opacity=".6" transform={`translate(${Math.sin(frame/12+i)*8} ${Math.cos(frame/11+i)*9})`}/>)}</>:null}
  {crack?<g transform="translate(-70 -40) scale(1.12)"><Wall frame={frame} fixed={false}/><path d="M535 900 l-30 150 42 70 -24 160" stroke="#171311" strokeWidth="12" fill="none"/>{[0,1,2,3,4,5].map(i=><path key={i} d={`M${390+i*62} ${1500+(i%2)*20} l${-12+i*5} -${24+i*5}`} stroke="#c2a27a" strokeWidth="9" opacity=".65" transform={`translate(${Math.sin(frame/9+i)*8} ${Math.cos(frame/8+i)*5})`}/>)}</g>:null}
  {repair&&!repairDetail?<g transform={`translate(${Math.sin(frame/9)*12} ${Math.sin(frame/7)*5})`}><Traveler x={740} y={1390} frame={frame} scale={1.12} gesture/><path d="M700 1260 Q650 1190 620 1130" stroke="#a88a64" strokeWidth="18" fill="none" strokeLinecap="round"/><rect x={600+Math.sin(frame/6)*8} y={1110-Math.abs(Math.sin(frame/8))*16} width="125" height="72" rx="9" fill="#8b765b" stroke="#c3a57b" strokeWidth="7"/></g>:null}
  {repairDetail?<g transform={`translate(${Math.sin(frame/7)*8} ${Math.cos(frame/9)*5})`}><path d="M610 1450 Q650 1350 760 1320 L825 1380 Q770 1450 700 1490Z" fill="#211f1c" stroke="#a78d6b" strokeWidth="8"/><path d="M680 1400 Q740 1340 800 1310" fill="none" stroke="#b89c76" strokeWidth="24" strokeLinecap="round"/><rect x={770+Math.sin(frame/6)*7} y={1260-Math.abs(Math.sin(frame/8))*18} width="155" height="88" rx="10" fill="#8b765b" stroke="#d0b18a" strokeWidth="8"/></g>:null}
  {question?<><Traveler x={310} y={1450} frame={frame} scale={.9} gesture/><Traveler x={770} y={1450} frame={frame+15} scale={.9}/></>:null}
 </>:null}
 {secret?<g>
  <Wall frame={frame} fixed/>
  <path d="M210 1500 L270 1660 820 1660 900 1500" fill="#161a1b" stroke="#b28e66" strokeWidth="8"/>
  <path d="M270 1660 Q520 1590 820 1660 L820 1840 270 1840Z" fill="#473b2e"/>
  <path d="M380 1730 Q540 1670 710 1730" fill="none" stroke="#d7b781" strokeWidth="6" opacity=".5"/>
  <path d="M540 1450 L540 1660" stroke="#e8c995" strokeWidth="5" opacity=".5" strokeDasharray="12 16"/>
 </g>:null}
 {ending?<g><Wall frame={frame} fixed/><Traveler x={390} y={1490} frame={frame} scale={.48}/><Traveler x={570} y={1500} frame={frame+19} scale={.45}/></g>:null}
 {finale?<g><Wall frame={frame} fixed/><path d="M0 1560 Q280 1430 520 1510 T1080 1460" fill="none" stroke="#c9b28b" strokeWidth="8" opacity=".35"/><Traveler x={330} y={1510} frame={frame} scale={.68}/><Traveler x={720} y={1500} frame={frame+23} scale={.62}/><path d="M820 330 L560 1450 M900 350 L650 1440" stroke="#f6d7a0" strokeWidth="12" opacity=".14"/><ellipse cx="540" cy="1250" rx="440" ry="210" fill="url(#wallLight)" opacity=".35"/></g>:null}
 {Array.from({length:28},(_,i)=><circle key={i} cx={(i*191+frame*(i%3+1)*.3)%1080} cy={(i*97+frame*(i%4+1)*.5)%1750} r={2+i%3} fill="#ead7b6" opacity={.12+i%4*.05}/>)}
 <rect width="1080" height="1920" fill="none" stroke="#e6d6bd" strokeOpacity=".12" strokeWidth="18"/>
 </svg>;
};
