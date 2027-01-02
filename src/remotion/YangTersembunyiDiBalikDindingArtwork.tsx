import React from "react";

type Props = { sceneId: string; frame: number };

const Traveler: React.FC<{x:number;y:number;scale?:number;frame:number;gesture?:"walk"|"ask"|"point"|"still"}> = ({x,y,scale=1,frame,gesture="still"}) => {
 const step=Math.sin(frame/7)*9;
 const arm=gesture==="ask"?-42:gesture==="point"?-65:gesture==="walk"?step:0;
 return <g transform={`translate(${x} ${y+Math.sin(frame/15)*2}) scale(${scale})`}>
  <ellipse cy="12" rx="48" ry="14" fill="#080d12" opacity=".5"/>
  <path d={`M-31 -100 Q-45 -48 -52 20 L-65 150 Q0 170 65 150 L52 20 Q45 -48 31 -100Z`} fill="#262522" stroke="#a28a68" strokeWidth="5"/>
  <path d="M-34 -102 Q-42 -160 0 -165 Q42 -160 34 -102 L45 -72 Q0 -43 -45 -72Z" fill="#171918" stroke="#aa9270" strokeWidth="5"/>
  <path d={`M-34 -55 Q-67 -15 ${-72+step} 36`} stroke="#927d60" strokeWidth="16" fill="none" strokeLinecap="round"/>
  <g transform={`rotate(${gesture==="ask"?arm+Math.sin(frame/10)*7:gesture==="point"?arm+Math.sin(frame/12)*4:step*.45} 35 -55)`}>
   <path d="M35 -55 Q62 -25 70 20" stroke="#927d60" strokeWidth="16" fill="none" strokeLinecap="round"/>
   {gesture==="ask"||gesture==="point"?<path d="M70 20 Q84 -10 92 -62" stroke="#a58e6c" strokeWidth="13" fill="none" strokeLinecap="round"/>:null}
  </g>
  <path d={`M-25 145 L${-35+step} 198 M25 145 L${35-step} 198`} stroke="#171a1b" strokeWidth="21" strokeLinecap="round"/>
 </g>
};

const Wall: React.FC<{frame:number;stable?:boolean;close?:boolean}> = ({frame,stable=false,close=false}) => {
 const lean=stable?0:5+Math.sin(frame/19)*.8;
 const settling=stable?0:Math.sin(frame/24)*2;
 return <g transform={`translate(0 ${settling}) rotate(${lean} 540 1160) scale(${close?1.12:1})`}>
  <path d="M100 850 L980 850 L950 1490 L125 1490Z" fill="#514536" stroke="#b99a70" strokeWidth="15"/>
  {Array.from({length:6},(_,r)=>Array.from({length:5},(_,c)=>{
   const x=135+c*165+(r%2)*55,y=885+r*96;
   const crack= !stable && r===2 && c===2;
   return <g key={r+"-"+c}>
    <path d={`M${x} ${y} l150 0 0 82 -150 0Z`} fill={["#79664e","#8b7559","#675743"][(r+c)%3]} stroke="#342c25" strokeWidth="8"/>
    <path d={`M${x+15} ${y+14} l105 0`} stroke="#d0b28a" strokeWidth="4" opacity=".24"/>
    {crack?<path d={`M${x+78} ${y+3} l-15 35 18 20 -12 25`} stroke="#171311" strokeWidth="7" fill="none"/>:null}
   </g>;
  }))}
  {!stable?<path d="M520 870 l-28 160 35 85 -20 150" stroke="#191512" strokeWidth="11" fill="none"/>:null}
 </g>;
};

const Dust: React.FC<{frame:number;count?:number}> = ({frame,count=32}) => <g>
 {Array.from({length:count},(_,i)=><circle key={i} cx={(i*173+frame*(.25+i%3*.13))%1080} cy={(i*97-frame*(.35+i%4*.12)+1900)%1900} r={2+i%3} fill="#ead4ad" opacity={.18+i%4*.06}/>)}
</g>;

export const WallStoryArtwork: React.FC<Props> = ({sceneId,frame}) => {
 const town=sceneId.includes("kota-menjelang");
 const refusal=sceneId.includes("kota-menolak");
 const discovery=sceneId.includes("miring-ditemukan");
 const crack=sceneId.includes("retakan");
 const repairStart=sceneId.includes("memperbaiki-mulai");
 const repairClose=sceneId.includes("memperbaiki-batu");
 const question=sceneId.includes("pertanyaan");
 const secret=sceneId.includes("rahasia");
 const future=sceneId.includes("masa-depan");
 const finale=sceneId.includes("hikmah");
 const dawn=future||finale;
 const sky=dawn?"#8b9c91":"#172737";
 return <svg viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice" style={{width:"100%",height:"100%",display:"block"}}>
  <defs>
   <linearGradient id="wsky" x2="0" y2="1"><stop stopColor={sky}/><stop offset=".62" stopColor={dawn?"#e2bd8c":"#806c59"}/><stop offset="1" stopColor={dawn?"#a18b70":"#302d2a"}/></linearGradient>
   <linearGradient id="ground" x2="0" y2="1"><stop stopColor="#77634b"/><stop offset="1" stopColor="#252726"/></linearGradient>
   <radialGradient id="sun"><stop stopColor="#ffe0a8" stopOpacity=".85"/><stop offset="1" stopColor="#f0c68c" stopOpacity="0"/></radialGradient>
   <linearGradient id="earth" x2="0" y2="1"><stop stopColor="#967957"/><stop offset="1" stopColor="#30271f"/></linearGradient>
  </defs>
  <rect width="1080" height="1920" fill="url(#wsky)"/>
  <circle cx={dawn?790:850} cy={dawn?480:600} r="370" fill="url(#sun)" opacity={dawn?1:.55}/>
  <path d="M0 890 L150 680 280 810 420 650 570 830 760 670 900 800 1080 660 L1080 1490 0 1490Z" fill="#263131" opacity=".42"/>
  <path d="M0 1460 Q260 1370 540 1450 T1080 1400 L1080 1920 0 1920Z" fill="url(#ground)"/>

  {town?<g>
   {[0,1,2,3,4].map(i=><g key={i} transform={`translate(${-100+i*255} 0)`}>
    <path d="M0 1110 L0 760 185 675 380 760 380 1130Z" fill="#665340" stroke="#b2946c" strokeWidth="9"/>
    <path d="M-15 760 L185 600 395 760Z" fill="#40362d"/>
    <path d="M125 1130 L125 930 Q185 860 245 930 L245 1130Z" fill="#201f1c"/>
    <rect x="42" y="850" width="54" height="90" fill="#25231f" stroke="#b28e66" strokeWidth="5"/>
   </g>)}
   <path d="M0 1210 Q520 1090 1080 1200" fill="none" stroke="#c2a477" strokeWidth="8" opacity=".25"/>
   <Traveler x={410} y={1430} frame={frame} scale={1.05} gesture="walk"/><Traveler x={590} y={1440} frame={frame+17} scale={.92} gesture="walk"/>
   <path d="M160 1390 L160 1120 L280 1120 L280 1390" fill="none" stroke="#b28f68" strokeWidth="14"/>
  </g>:null}

  {refusal?<g>
   {[0,1,2].map(i=><g key={i} transform={`translate(${80+i*320} 0)`}>
    <path d="M0 1130 L0 770 230 690 460 770 460 1130Z" fill="#62513f" stroke="#ad8b64" strokeWidth="9"/>
    <path d="M140 1130 L140 875 Q230 800 320 875 L320 1130Z" fill="#201c19" stroke="#a58a66" strokeWidth="9"/>
   </g>)}
   <g transform={`translate(540 1030) rotate(${-5+Math.sin(frame/8)*2})`}>
    <rect x="-105" y="-190" width="210" height="330" fill="#30241c" stroke="#d0ad7c" strokeWidth="13"/>
    <path d="M0 -180 V135 M-90 -10 H90" stroke="#98734e" strokeWidth="8"/>
    <circle cx="72" cy="-5" r="9" fill="#e0bd83"/>
   </g>
   <Traveler x={350} y={1480} frame={frame} scale={.9} gesture="still"/><Traveler x={720} y={1480} frame={frame+12} scale={.9} gesture="still"/>
   <path d="M450 1250 Q540 1210 630 1250" stroke="#d6b78a" strokeWidth="5" fill="none" opacity=".3"/>
  </g>:null}

  {discovery?<g>
   <Wall frame={frame}/>
   <Traveler x={240} y={1510} frame={frame} scale={.66} gesture="point"/><Traveler x={400} y={1515} frame={frame+13} scale={.62}/>
   <path d="M90 1580 Q300 1510 520 1570 T1000 1550" fill="none" stroke="#c9a77b" strokeWidth="8" opacity=".4"/>
   <path d="M760 620 L610 850" stroke="#e5c795" strokeWidth="5" opacity=".45"/>
  </g>:null}

  {crack?<g>
   <Wall frame={frame} close/>
   <path d="M535 830 l-42 160 38 95 -27 155 42 70 -18 120" stroke="#171310" strokeWidth="17" fill="none"/>
   <path d="M535 1030 l-95 70 -30 105 M540 1200 l105 70 25 100" stroke="#211912" strokeWidth="10" fill="none"/>
   {[0,1,2,3,4,5,6,7].map(i=><g key={i} transform={`translate(${440+i*35+Math.sin(frame/8+i)*12} ${1410+((frame*2+i*37)%170)}) rotate(${i*17})`}><path d="M0 0 l20 -10 14 22 -20 14Z" fill="#b59a77" opacity=".8"/></g>)}
   <ellipse cx="530" cy="1450" rx="430" ry="100" fill="#d7c09d" opacity=".08"/>
  </g>:null}

  {repairStart?<g>
   <Wall frame={frame}/>
   <Traveler x={745} y={1450} frame={frame} scale={1.1} gesture="point"/>
   <path d="M700 1280 Q650 1210 610 1160" stroke="#9f8665" strokeWidth="18" fill="none" strokeLinecap="round"/>
   <g transform={`translate(${600+Math.sin(frame/7)*9} ${1120-Math.abs(Math.sin(frame/8))*18}) rotate(-12)`}>
    <path d="M-70 -30 L55 -50 82 20 -35 52Z" fill="#8d7658" stroke="#d1b187" strokeWidth="9"/>
   </g>
   <path d="M630 1500 Q730 1430 835 1490" stroke="#c5a77e" strokeWidth="6" fill="none" opacity=".5"/>
  </g>:null}

  {repairClose?<g>
   <Wall frame={frame} close stable/>
   <g transform={`translate(730 ${1360+Math.sin(frame/7)*7})`}>
    <path d="M-120 110 Q-100 -10 -10 -50 Q70 -75 130 0 L105 135Z" fill="#292724" stroke="#9d8564" strokeWidth="9"/>
    <path d="M-65 -20 Q0 -95 90 -60" fill="none" stroke="#b59a76" strokeWidth="28" strokeLinecap="round"/>
    <path d="M-40 -50 Q20 -115 75 -85" stroke="#d0b48b" strokeWidth="7" fill="none"/>
   </g>
   <g transform={`translate(${620+Math.sin(frame/6)*5} ${1190-Math.abs(Math.sin(frame/8))*12})`}>
    <path d="M-70 -35 L70 -50 92 42 -52 55Z" fill="#927a5b" stroke="#d8ba8f" strokeWidth="10"/>
   </g>
   {[0,1,2,3,4].map(i=><path key={i} d={`M${500+i*24} 1110 q-18 -32 -8 -58`} stroke="#d8c5a7" strokeWidth="4" opacity=".3"/> )}
  </g>:null}

  {question?<g>
   <Wall frame={frame} stable/>
   <Traveler x={300} y={1500} frame={frame} scale={1.02} gesture="ask"/>
   <Traveler x={770} y={1500} frame={frame+11} scale={1.02} gesture="still"/>
   <path d="M360 1190 Q540 1090 710 1190" fill="none" stroke="#e5c18b" strokeWidth="6" strokeDasharray="10 18" opacity=".25"/>
   <ellipse cx="540" cy="1330" rx="470" ry="190" fill="url(#sun)" opacity=".2"/>
  </g>:null}

  {secret?<g>
   <Wall frame={frame} stable/>
   <path d="M0 1510 L1080 1510 L1080 1920 L0 1920Z" fill="#171b1b"/>
   <path d="M0 1540 Q260 1490 520 1540 T1080 1520 L1080 1650 Q800 1610 540 1650 T0 1640Z" fill="url(#earth)" stroke="#b28c62" strokeWidth="8"/>
   <path d="M220 1650 Q540 1540 860 1650 L860 1850 Q540 1780 220 1850Z" fill="#34291f" stroke="#a78359" strokeWidth="9"/>
   <path d="M310 1720 Q540 1650 770 1720" stroke="#d9bd8d" strokeWidth="6" fill="none" opacity=".5"/>
   <path d="M540 1450 L540 1690" stroke="#f0d39e" strokeWidth="5" strokeDasharray="12 18" opacity=".55"/>
   <circle cx="540" cy="1740" r="180" fill="url(#sun)" opacity=".28"/>
  </g>:null}

  {future?<g>
   <Wall frame={frame} stable/>
   <path d="M0 1540 Q260 1450 540 1530 T1080 1500 L1080 1920 0 1920Z" fill="#8b795f" opacity=".45"/>
   <Traveler x={430} y={1530} frame={frame} scale={.62} gesture="walk"/><Traveler x={610} y={1540} frame={frame+18} scale={.62} gesture="walk"/>
   <path d="M800 410 L620 1510 M900 420 L710 1500" stroke="#f6d9a8" strokeWidth="18" opacity=".14"/>
   <ellipse cx="790" cy="470" rx="360" ry="270" fill="url(#sun)" opacity=".6"/>
  </g>:null}

  {finale?<g>
   <Wall frame={frame} stable/>
   <path d="M0 1540 Q270 1450 540 1530 T1080 1490 L1080 1920 0 1920Z" fill="#8a765c" opacity=".35"/>
   <Traveler x={360} y={1540} frame={frame} scale={.72} gesture="walk"/><Traveler x={540} y={1545} frame={frame+16} scale={.72} gesture="walk"/>
   <path d="M610 1490 L850 500 M710 1500 L930 520" stroke="#f5d6a0" strokeWidth="20" opacity=".12"/>
   <path d="M0 1260 Q300 1160 550 1260 T1080 1230" fill="none" stroke="#e3c99e" strokeWidth="7" opacity=".22"/>
  </g>:null}

  <Dust frame={frame} count={town||refusal?22:38}/>
  <rect width="1080" height="1920" fill="none" stroke="#e6d6bd" strokeOpacity=".12" strokeWidth="18"/>
 </svg>;
};
