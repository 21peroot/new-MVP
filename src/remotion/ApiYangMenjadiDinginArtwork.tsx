import React from "react";

type Props = { sceneId: string; frame: number };

const FireParticles: React.FC<{ frame: number; count?: number; cool?: boolean }> = ({ frame, count = 42, cool = false }) => (
  <g>
    {Array.from({ length: count }, (_, i) => {
      const x = (i * 173 + 47) % 1080;
      const travel = (frame * (1.4 + (i % 5) * 0.42) + i * 61) % 1480;
      const y = 1660 - travel;
      const drift = Math.sin(frame / 13 + i * 2) * (cool ? 24 : 42);
      const size = 3 + (i % 5) * 1.8;
      return <circle key={i} cx={x + drift} cy={y} r={size} fill={cool ? "#c9f4ff" : i % 4 === 0 ? "#ffe9a8" : "#ff7a32"} opacity={Math.max(0.12, 0.78 - travel / 1900)} />;
    })}
  </g>
);

const CrowdFigure: React.FC<{ x: number; y: number; frame: number; index: number; action?: "point" | "raise" | "carry" }> = ({ x, y, frame, index, action = "raise" }) => {
  const swing = Math.sin(frame / (5.5 + index * 0.4) + index) * 17;
  const step = Math.sin(frame / 8 + index * 1.7) * 8;
  const stride = Math.sin(frame / 5.5 + index) * 13;
  return (
    <g transform={`translate(${x + step} ${y + Math.sin(frame / 12 + index) * 3})`}>
      <ellipse cy="8" rx="32" ry="9" fill="#090d12" opacity=".5" />
      <path d="M-18 -52 Q-26 -20 -31 12 L-37 75 Q0 88 37 75 L31 12 Q26 -20 18 -52Z" fill={index % 2 ? "#33271f" : "#4b3324"} stroke="#96704b" strokeWidth="3" />
      <path d={`M-13 68 L${-20 + stride} 119 M13 68 L${20 - stride} 119`} fill="none" stroke="#2a211c" strokeWidth="16" strokeLinecap="round"/>
      <circle cy="-65" r="19" fill="#38271e" stroke="#a27a50" strokeWidth="3" />
      {action === "carry" ? <>
        <path d="M-20 -36 Q-40 -12 -54 -5 M20 -36 Q40 -12 54 -5" fill="none" stroke="#a17a51" strokeWidth="11" strokeLinecap="round" />
        <path d="M-60 -10 L60 -10" stroke="#76502f" strokeWidth="15" strokeLinecap="round" />
      </> : <>
        <path d="M-20 -36 Q-47 -20 -53 5" fill="none" stroke="#a17a51" strokeWidth="11" strokeLinecap="round" />
        <g transform={`rotate(${action === "point" ? -28 + swing * .25 : swing} 20 -36)`}>
          <path d="M20 -36 Q43 -65 57 -94" fill="none" stroke="#a17a51" strokeWidth="11" strokeLinecap="round" />
          <path d="M57 -94 l-8 -17 M57 -94 l11 -13" stroke="#c09564" strokeWidth="5" strokeLinecap="round" />
        </g>
      </>}
    </g>
  );
};

const IbrahimSilhouette: React.FC<{ frame: number; safe?: boolean }> = ({ frame, safe = false }) => (
  <g transform={`translate(540 ${1190 + Math.sin(frame / 17) * 2})`}>
    <ellipse cy="8" rx="78" ry="23" fill="#071018" opacity=".38" />
    <path d="M-37 -180 Q-48 -110 -65 -35 L-91 210 Q0 240 91 210 L65 -35 Q48 -110 37 -180Z" fill={safe ? "#1d2b2a" : "#161a1b"} stroke={safe ? "#9c9b78" : "#9d7955"} strokeWidth="7" />
    <path d="M-38 -178 Q-50 -248 0 -258 Q50 -248 38 -178 L48 -133 Q0 -108 -48 -133Z" fill="#211e1a" stroke={safe ? "#aaa184" : "#aa8965"} strokeWidth="6" />
    <path d="M-44 -118 Q0 -82 44 -118" fill="none" stroke="#b89a75" strokeWidth="5" opacity=".5" />
    <path d="M-58 -120 Q-110 -78 -116 -22" fill="none" stroke={safe ? "#9c9b78" : "#9d7955"} strokeWidth="19" strokeLinecap="round" />
    <path d={`M58 -120 Q${92 + Math.sin(frame / 18) * 4} -70 92 -12`} fill="none" stroke={safe ? "#9c9b78" : "#9d7955"} strokeWidth="19" strokeLinecap="round" />
  </g>
);

const Flames: React.FC<{ frame: number; subdued?: boolean }> = ({ frame, subdued = false }) => (
  <g>
    {Array.from({ length: 13 }, (_, i) => {
      const x = -20 + i * 94;
      const height = (subdued ? 210 : 510) + Math.sin(frame / 7 + i * 1.8) * (subdued ? 35 : 125);
      const sway = Math.sin(frame / 10 + i) * (subdued ? 13 : 48);
      const base = 1700 + (i % 3) * 25;
      return <g key={i} transform={`translate(${sway} 0)`}>
        <path d={`M${x} ${base} C${x - 72} ${base - height * .38} ${x + 48} ${base - height * .68} ${x + 5} ${base - height} C${x + 118} ${base - height * .68} ${x + 122} ${base - height * .25} ${x + 75} ${base}Z`} fill={subdued ? "#a9e8f2" : "#ed4b1e"} opacity={subdued ? ".24" : ".72"} />
        <path d={`M${x + 24} ${base} C${x - 4} ${base - height * .32} ${x + 77} ${base - height * .55} ${x + 48} ${base - height * .78} C${x + 125} ${base - height * .38} ${x + 94} ${base - height * .14} ${x + 75} ${base}Z`} fill={subdued ? "#e5fbff" : "#ffb13b"} opacity={subdued ? ".42" : ".86"} />
      </g>;
    })}
  </g>
);

export const FireStoryArtwork: React.FC<Props> = ({ sceneId, frame }) => {
  const anger = sceneId === "scene-01-kemarahan-kaum";
  const pyre = sceneId === "scene-02-persiapan-api";
  const inferno = sceneId === "scene-03-kobaran-api";
  const prophet = sceneId === "scene-04-nabi-ibrahim-di-hadapan-api";
  const miracle = sceneId === "scene-05-mukjizat-api-dingin";
  const ending = sceneId === "scene-06-keselamatan-ibrahim";
  const cool = miracle || ending;
  const cooling = miracle ? Math.min(1, Math.max(0, frame / 190)) : ending ? 1 : 0;
  const glow = inferno || prophet;
  const ember = Math.sin(frame / 8) * 18;
  return (
    <svg viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice" style={{ width: "100%", height: "100%", display: "block" }}>
      <defs>
        <filter id="smokeBlur"><feGaussianBlur stdDeviation="22"/></filter>
        <linearGradient id="fireSky" x2="0" y2="1"><stop stopColor="#090f1a"/><stop offset=".48" stopColor="#321d1a"/><stop offset="1" stopColor="#130e10"/></linearGradient>
        <linearGradient id="coolSky" x2="0" y2="1"><stop stopColor="#102638"/><stop offset=".5" stopColor="#42616a"/><stop offset="1" stopColor="#162d32"/></linearGradient>
        <linearGradient id="groundFire" x2="0" y2="1"><stop stopColor="#4c281c"/><stop offset="1" stopColor="#100e12"/></linearGradient>
        <radialGradient id="fireGlow"><stop stopColor="#ffb34d" stopOpacity=".68"/><stop offset=".55" stopColor="#ed4c20" stopOpacity=".24"/><stop offset="1" stopColor="#ed4c20" stopOpacity="0"/></radialGradient>
        <radialGradient id="coolGlow"><stop stopColor="#e3fbff" stopOpacity=".82"/><stop offset=".48" stopColor="#9bd9e6" stopOpacity=".3"/><stop offset="1" stopColor="#9bd9e6" stopOpacity="0"/></radialGradient>
      </defs>
      <rect width="1080" height="1920" fill="url(#fireSky)" />
      <rect width="1080" height="1920" fill="url(#coolSky)" opacity={cool ? cooling : 0} />
      <g opacity=".7" transform={`translate(${Math.sin(frame / 80) * 22} 0)`}>
        <path d="M-30 520 L140 330 L300 480 L480 260 L650 460 L850 300 L1120 510 L1120 930 L-30 930Z" fill={cool ? "#203a43" : "#171b24"} />
        <path d="M-40 700 Q180 530 330 680 T650 640 T1120 680 L1120 1100 L-40 1100Z" fill={cool ? "#29434a" : "#211b20"} opacity=".9"/>
      </g>
      <ellipse cx="540" cy={glow ? 1260 : 1500} rx={glow ? 640 : 520} ry={glow ? 720 : 420} fill={cool ? "url(#coolGlow)" : "url(#fireGlow)"} opacity={cool ? .8 : .85} />
      <path d="M-50 1510 Q170 1380 350 1480 T720 1440 T1130 1490 L1130 1950 L-50 1950Z" fill={cool ? "#243b39" : "url(#groundFire)"} />
      <path d="M-40 1620 Q180 1530 340 1610 T690 1570 T1120 1620" fill="none" stroke={cool ? "#a4c8bb" : "#8c4a2c"} strokeWidth="13" opacity=".35" transform={`translate(0 ${ember})`} />
      {anger ? <>
        <g opacity=".9">
          <path d="M170 1300 L260 1100 L350 1290Z M700 1290 L790 1080 L890 1300Z" fill="#4c3a2d" stroke="#8c6c4d" strokeWidth="12"/>
          <path d="M260 1135 L295 1175 L270 1215 L230 1175Z M790 1115 L830 1160 L800 1200 L760 1160Z" fill="#1a1716" stroke="#a27a50" strokeWidth="7"/>
        </g>
        {[0,1,2,3,4,5,6].map(i => <CrowdFigure key={i} x={90+i*145} y={1450+(i%2)*65} frame={frame} index={i} action={i%3===0?"point":"raise"} />)}
        <path d="M400 1040 Q540 960 680 1040" fill="none" stroke="#d9a56a" strokeWidth="5" strokeDasharray="10 16" opacity=".28"/>
      </> : null}
      {pyre ? <>
        {[0,1,2,3,4,5].map(i => <g key={i} transform={`translate(${120+i*145} ${1380+Math.sin(frame/12+i)*9}) rotate(${(i%2?1:-1)*8})`}>
          <rect x="-95" y="-30" width="190" height="54" rx="16" fill="#5b351f" stroke="#bd8953" strokeWidth="8"/>
          <path d="M-70 -2 L70 -2" stroke="#d1a06a" strokeWidth="5" opacity=".45"/>
        </g>)}
        <CrowdFigure x={170} y={1270} frame={frame} index={1} action="carry"/>
        <CrowdFigure x={875} y={1290} frame={frame+17} index={3} action="carry"/>
        <path d="M0 1770 Q280 1690 540 1760 T1080 1730" stroke="#ff9b3d" strokeWidth="15" fill="none" opacity=".38"/>
        <g transform={`translate(${Math.sin(frame / 8) * 5} 0)`}>
          <path d="M92 1370 Q70 1320 94 1270 Q120 1320 92 1370Z M965 1380 Q945 1330 968 1285 Q992 1335 965 1380Z" fill="#ff9b3d" opacity=".85"/>
          <path d="M92 1360 Q85 1330 94 1305 Q108 1335 92 1360Z M965 1370 Q958 1340 968 1315 Q980 1345 965 1370Z" fill="#fff0a0"/>
        </g>
      </> : null}
      {inferno ? <>
        <g opacity=".24" fill="none" stroke="#6d7479" strokeWidth="42" strokeLinecap="round" filter="url(#smokeBlur)">
          {[0,1,2,3,4].map(i => <path key={i} d={`M${180+i*170} 1160 Q${120+i*190} 930 ${250+i*145} 690 T${220+i*170} 280`} opacity={.3+i*.08} transform={`translate(${Math.sin(frame/20+i)*35} 0)`}/>)}
        </g>
        <Flames frame={frame} />
        <path d="M0 1480 Q270 1300 540 1450 T1080 1400 L1080 1920 L0 1920Z" fill="#171116" opacity=".5"/>
        <FireParticles frame={frame} count={78}/>
        <g fill="#f7a34d" opacity=".12"><circle cx="540" cy="1110" r="520"/><circle cx="540" cy="1110" r="390"/></g>
      </> : null}
      {prophet ? <>
        <Flames frame={frame} />
        <ellipse cx="540" cy="1160" rx="470" ry="640" fill="#080d13" opacity=".34"/>
        <IbrahimSilhouette frame={frame}/>
        <path d="M250 1700 Q540 1590 830 1700" stroke="#f4a54e" strokeWidth="22" opacity=".3" fill="none"/>
        <FireParticles frame={frame} count={66}/>
        <ellipse cx="540" cy="1180" rx="225" ry="360" fill="url(#fireGlow)" opacity=".16"/>
        <path d="M-20 980 Q260 850 540 980 T1100 960" fill="none" stroke="#ffb34d" strokeWidth="18" opacity={.24 * (1-cooling)} transform={`translate(${Math.sin(frame/11)*24} 0)`}/>
      </> : null}
      {miracle ? <>
        <g opacity={1 - cooling}><Flames frame={frame} /></g>
        <g opacity={cooling}><Flames frame={frame} subdued /></g>
        <IbrahimSilhouette frame={frame} safe/>
        <g opacity=".72">
          {[0,1,2,3,4].map(i => <path key={i} d={`M-80 ${1000+i*120} Q260 ${850+i*120} 540 ${1000+i*120} T1160 ${980+i*120}`} fill="none" stroke="#c9f5ff" strokeWidth={7-i} opacity={.65-i*.08} transform={`translate(${Math.sin(frame/15+i)*28} ${Math.cos(frame/17+i)*12})`} />)}
        </g>
        <g opacity={1 - cooling}><FireParticles frame={frame} count={56}/></g>
        <g opacity={cooling}><FireParticles frame={frame} count={56} cool/></g>
        <circle cx="540" cy="1050" r={220+Math.sin(frame/14)*20} fill="none" stroke="#e4fbff" strokeWidth="5" opacity=".34"/>
        <circle cx="540" cy="1050" r="330" fill="none" stroke="#b6e9f1" strokeWidth="3" strokeDasharray="18 24" opacity=".25" transform={`rotate(${frame*.35} 540 1050)`}/>
      </> : null}
      {ending ? <>
        <g opacity=".8">
          {[0,1,2,3,4,5,6].map(i => <g key={i} transform={`translate(${90+i*150} ${1600+Math.sin(frame/18+i)*9})`}>
            <path d="M0 0 Q-30 -65 -8 -95 Q12 -62 0 0" fill="#79aa83"/>
            <path d="M0 0 Q30 -52 48 -72 Q50 -24 0 0" fill="#b3c99b"/>
            <path d="M0 0 L0 55" stroke="#617e64" strokeWidth="6"/>
          </g>)}
        </g>
        <IbrahimSilhouette frame={frame} safe/>
        <FireParticles frame={frame} count={18} cool/>
        <path d="M540 0 L390 1540 L700 1540Z" fill="#e8f3d4" opacity=".05"/>
        <ellipse cx="540" cy="1200" rx="420" ry="540" fill="url(#coolGlow)" opacity=".22"/>
      </> : null}
      <rect width="1080" height="1920" fill="#05080d" opacity={cool ? .12 : .2}/>
      <rect x="16" y="16" width="1048" height="1888" fill="none" stroke={cool ? "#d7f1ec" : "#f1c18b"} strokeOpacity=".12" strokeWidth="12"/>
    </svg>
  );
};
