import React from "react";
import { FireStoryArtwork } from "./ApiYangMenjadiDinginArtwork";
import { WallStoryArtwork } from "./YangTersembunyiDiBalikDindingArtwork";
import { BatuDariLangitArtwork } from "./BatuDariLangitArtwork";
import { CinematicFinish, cinematicCameraTransform } from "./CinematicCamera";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from "remotion";

type VisualLayer = {
  media_path: string;
  role?: string;
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  opacity?: number;
  z_index?: number;
  movement?: "static" | "drift" | "rise" | "sway" | "slow_push_in" | "cloud_drift" | "lightning";
  blend_mode?: "normal" | "screen" | "multiply" | "overlay" | "lighten";
};
type Scene = {
  scene_id: string;
  duration_frames: number;
  narration?: string;
  narration_cues?: { start_frame: number; end_frame: number; text: string; highlight?: string }[];
  visual: {
    mode: "ai" | "asset" | "procedural";
    brief: string;
    mood?: string | null;
    weather?: string | null;
    media_path?: string | null;
    layers?: VisualLayer[];
  };
  camera?: { movement?: string };
  on_screen_text?: string[];
  transition_out?: "cut" | "fade";
  audio_cues?: { media_path: string; start_frame: number; duration_frames?: number | null; volume: number }[];
};
type Props = {
  project_id: string;
  title: string;
  scenes: Scene[];
  audio?: { narration_path?: string | null; music_path?: string | null; spectrum?: number[][] };
};

const TRANSITION_FRAMES = 36;
const sceneStartFrames = (scenes: Scene[]) => {
  const starts: number[] = [];
  let cursor = 0;
  scenes.forEach((scene, index) => {
    starts.push(cursor);
    const overlapsNext = index < scenes.length - 1 && scene.transition_out === "fade";
    cursor += scene.duration_frames - (overlapsNext ? TRANSITION_FRAMES : 0);
  });
  return { starts, duration: cursor };
};

export const calculateMetadata = ({ props }: { props: Props }) => ({
  durationInFrames: Math.max(1, sceneStartFrames(props.scenes).duration),
});

const Sky: React.FC<{ frame: number; dawn?: boolean }> = ({ frame, dawn }) => (
  <>
    <rect width="1080" height="1920" fill={dawn ? "url(#dawnSky)" : "url(#stormSky)"} />
    <g opacity={dawn ? 0.26 : 0.48} transform={`translate(${Math.sin(frame / 70) * 22} 0)`}>
      <path d="M-80 360 C90 220 170 310 300 230 S560 160 700 270 S930 210 1160 310 L1160 700 L-80 700Z" fill="#182a3b" />
      <path d="M-90 500 C120 350 230 455 370 350 S650 300 800 400 S1000 340 1170 430 L1170 760 L-90 760Z" fill="#0c1c2b" opacity=".85"/>
    </g>
    {dawn ? <><circle cx="780" cy="470" r="170" fill="#f7c982" opacity=".12"/><circle cx="780" cy="470" r="92" fill="#f5d5a0" opacity=".72"/></> : null}
    {!dawn ? <path d="M-30 560 L190 430 L260 500 L390 340 L520 490 L690 300 L780 420 L920 335 L1110 510 L1110 760 L-30 760Z" fill="#101f2d" opacity=".72"/> : null}
  </>
);

const Lightning: React.FC<{ frame: number; active?: boolean }> = ({ frame, active = true }) => {
  const beat = frame % 173;
  const opacity = active && beat < 5 ? interpolate(beat, [0, 1, 4], [0.72, 0.32, 0], { extrapolateRight: "clamp" }) : 0;
  return <g opacity={opacity}>
    <path d="M755 220 L690 430 L760 412 L700 640 L850 375 L770 393 L825 220Z" fill="#d7efff" />
    <path d="M755 220 L690 430 L760 412 L700 640 L850 375 L770 393 L825 220Z" fill="none" stroke="#fff" strokeWidth="18" opacity=".3"/>
  </g>;
};

const Rain: React.FC<{ frame: number; count?: number }> = ({ frame, count = 46 }) => (
  <g opacity=".38" stroke="#b9d9e8" strokeWidth="3" strokeLinecap="round">
    {Array.from({ length: count }, (_, i) => {
      const x = (i * 137 + 23) % 1120;
      const y = ((i * 211 + frame * (9 + i % 4)) % 2050) - 80;
      return <line key={i} x1={x} y1={y} x2={x - 20} y2={y + 66} opacity={0.25 + (i % 5) * .08}/>;
    })}
  </g>
);

const Water: React.FC<{ frame: number; calm?: boolean }> = ({ frame, calm }) => (
  <g>
    <path d="M-30 990 Q130 920 270 990 T570 990 T870 990 T1140 990 L1140 1980 L-30 1980Z" fill={calm ? "#31566a" : "#102f43"}/>
    {[0,1,2,3,4,5,6].map((i) => {
      const speed = calm ? 0.7 + i * 0.08 : 1.8 + i * 0.32;
      const travel = (frame * speed * (i % 2 ? 1 : -1)) % 520;
      const bob = Math.sin(frame / (13 + i * 2) + i) * (calm ? 5 : 13);
      return <g key={i} transform={`translate(${travel - 260} ${bob})`}>
        <path d={`M-120 ${1120+i*125} Q40 ${1035+i*125} 190 ${1120+i*125} T500 ${1120+i*125} T810 ${1120+i*125} T1120 ${1120+i*125} T1430 ${1120+i*125}`}
          fill="none" stroke={calm ? "#a9c9ca" : "#83b4c4"} strokeWidth={i===0?11:5} opacity={.2+i*.025} strokeLinecap="round"/>
        <path d={`M-100 ${1145+i*125} Q70 ${1090+i*125} 240 ${1145+i*125} T580 ${1145+i*125} T920 ${1145+i*125} T1260 ${1145+i*125}`}
          fill="none" stroke="#d3e7e8" strokeWidth="3" opacity=".12"/>
      </g>;
    })}
    <path d="M-20 1040 Q140 900 280 1040 T560 1040 T840 1040 T1120 1040" fill="none" stroke="#b4d4dc" strokeWidth="13" opacity=".2"
      transform={`translate(${Math.sin(frame/17)*26} ${Math.cos(frame/23)*12})`}/>
  </g>
);

const Ark: React.FC<{ frame: number; x?: number; y?: number; scale?: number; sailing?: boolean }> = ({ frame, x=540, y=1010, scale=1, sailing=true }) => {
  // Forward travel is deliberately visible, with independent pitch and roll from the sea.
  const travel = sailing ? Math.sin(frame / 92) * 24 + (frame / 264) * 54 : Math.sin(frame / 70) * 9;
  const bob = Math.sin(frame / 11) * (sailing ? 13 : 4);
  const roll = Math.sin(frame / 19) * (sailing ? 2.2 : 0.6);
  const pitch = Math.sin(frame / 27) * (sailing ? 1.5 : 0.4);
  return (
  <g transform={`translate(${x + travel} ${y + bob}) rotate(${roll}) skewX(${pitch}) scale(${scale})`}>
    <path d="M-330 15 Q-280 150 -180 175 L220 175 Q305 145 350 15 L260 55 L-250 55Z" fill="#38251d" stroke="#9c7651" strokeWidth="12"/>
    <path d="M-270 60 L-220 -65 L200 -65 L270 60Z" fill="#64452f" stroke="#b18a5c" strokeWidth="12"/>
    <path d="M-190 -65 L-145 -150 L145 -150 L190 -65Z" fill="#493326" stroke="#9b7651" strokeWidth="10"/>
    <path d="M-120 -150 L-95 -220 L95 -220 L120 -150Z" fill="#30251f" stroke="#8b694a" strokeWidth="9"/>
    {[-230,-160,-90,-20,50,120,190].map((v) => <path key={v} d={`M${v} -52 l-22 95`} stroke="#c49a68" strokeWidth="5" opacity=".5"/>)}
    <path d="M-320 18 Q0 95 330 18" fill="none" stroke="#d2ae7a" strokeWidth="7" opacity=".7"/>
    <path d="M0 -225 L0 -380" stroke="#8c7053" strokeWidth="10"/>
    <path d="M0 -360 L145 -275 L0 -275Z" fill="#927452" opacity=".55"/>
    <path d="M-350 185 Q-250 205 -160 190 T40 190 T250 190 T370 180" fill="none" stroke="#d8edf0" strokeWidth="8" opacity=".48"
      transform={`translate(${-travel * .7} ${Math.sin(frame / 8) * 5})`}/>
    <path d="M-270 215 Q-190 230 -110 216 T50 216 T210 216" fill="none" stroke="#b6d9df" strokeWidth="5" opacity=".28"
      transform={`translate(${-travel} 0)`}/>
  </g>
  );
};

const Mountain: React.FC<{ frame: number; dawn?: boolean }> = ({ frame, dawn }) => (
  <g>
    <path d="M-50 1320 L180 900 L310 1050 L520 650 L680 930 L850 700 L1130 1170 L1130 1950 L-50 1950Z" fill={dawn ? "#344b4b" : "#172a37"}/>
    <path d="M360 960 L520 650 L680 930 L595 885 L530 785 L475 900Z" fill="#a9b7b2" opacity={dawn ? ".7" : ".16"}/>
    <path d="M690 960 L850 700 L1130 1170 L930 1040 L850 820 L780 940Z" fill="#8a9c9a" opacity={dawn ? ".45" : ".12"}/>
    <path d="M-50 1420 Q180 1290 350 1400 T700 1390 T1130 1370 L1130 1950 L-50 1950Z" fill="#0a1923" opacity=".6"
      transform={`translate(0 ${Math.sin(frame/65)*10})`}/>
  </g>
);

type FigureAction = "still" | "calling" | "climbing";
const BackFigure: React.FC<{ x: number; y: number; scale?: number; frame?: number; action?: FigureAction }> =
  ({ x,y,scale=1,frame=0,action="still" }) => {
  const wave = action === "calling";
  const climb = action === "climbing";
  const gesture = wave ? Math.sin(frame / 5.5) * 13 : climb ? Math.sin(frame / 7) * 18 : 0;
  const bodyBob = climb ? Math.abs(Math.sin(frame / 8)) * 5 : Math.sin(frame / 18) * 1.5;
  const step = climb ? Math.sin(frame / 7) * 8 : 0;
  return (
  <g transform={`translate(${x} ${y + bodyBob}) scale(${scale})`}>
    <ellipse cx="0" cy="8" rx="42" ry="18" fill="#02080d" opacity=".45"/>
    <g transform={`translate(0 ${climb ? -Math.max(0, frame / 264) * 28 : 0})`}>
      <path d="M-22 -70 Q-34 -32 -42 10 L-54 118 Q0 145 54 118 L42 10 Q34 -32 22 -70Z" fill="#171a1a" stroke="#927e62" strokeWidth="5"/>
      <path d="M-24 -78 Q-30 -124 0 -132 Q30 -124 24 -78 L35 -42 Q0 -20 -35 -42Z" fill="#242321" stroke="#a18b6c" strokeWidth="5"/>
      <path d="M-28 -55 Q0 -28 28 -55" fill="none" stroke="#b19a77" strokeWidth="4" opacity=".55"/>
      {wave ? <>
        <path d="M27 -48 Q54 -58 65 -25" fill="none" stroke="#927e62" strokeWidth="13" strokeLinecap="round"/>
        <g transform={`rotate(${gesture} 65 -25)`}>
          <path d="M65 -25 Q83 -64 92 -100" fill="none" stroke="#927e62" strokeWidth="14" strokeLinecap="round"/>
          <path d="M92 -100 l-10 -18 M92 -100 l4 -22 M92 -100 l17 -14" fill="none" stroke="#b49a75" strokeWidth="7" strokeLinecap="round"/>
        </g>
      </> : <>
        <path d={`M-27 -42 Q-55 -8 ${-62 + step} 35`} fill="none" stroke="#927e62" strokeWidth="14" strokeLinecap="round"/>
        <path d={`M27 -42 Q52 -4 ${58 - step} 30`} fill="none" stroke="#927e62" strokeWidth="14" strokeLinecap="round"/>
      </>}
      {climb ? <g opacity=".9">
        <path d={`M-22 112 L${-28 + step} 160`} stroke="#171a1a" strokeWidth="18" strokeLinecap="round"/>
        <path d={`M22 112 L${28 - step} 158`} stroke="#171a1a" strokeWidth="18" strokeLinecap="round"/>
      </g> : null}
    </g>
  </g>
  );
};

const SceneArtwork: React.FC<{ sceneId: string; frame: number }> = ({ sceneId, frame }) => {
  const flood = sceneId.includes("banjir");
  const arkScene = sceneId.includes("bahtera");
  const call = sceneId.includes("panggilan");
  const choice = sceneId.includes("pilihan");
  const wave = sceneId.includes("gelombang");
  const dawn = sceneId.includes("judi");
  return (
    <svg viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice" style={{ width:"100%", height:"100%", display:"block" }}>
      <defs>
        <linearGradient id="stormSky" x2="0" y2="1"><stop stopColor="#071421"/><stop offset=".55" stopColor="#263a49"/><stop offset="1" stopColor="#0c202d"/></linearGradient>
        <linearGradient id="dawnSky" x2="0" y2="1"><stop stopColor="#233b4a"/><stop offset=".48" stopColor="#a47c66"/><stop offset="1" stopColor="#d1a77a"/></linearGradient>
        <linearGradient id="sea" x2="0" y2="1"><stop stopColor="#376277"/><stop offset=".4" stopColor="#102f43"/><stop offset="1" stopColor="#06131f"/></linearGradient>
        <linearGradient id="waveFace" x2=".2" y2="1"><stop stopColor="#a9c8d0"/><stop offset=".16" stopColor="#3d7184"/><stop offset=".7" stopColor="#12394f"/><stop offset="1" stopColor="#061725"/></linearGradient>
        <radialGradient id="mist"><stop stopColor="#b9d0d0" stopOpacity=".42"/><stop offset="1" stopColor="#9bbbc7" stopOpacity="0"/></radialGradient>
      </defs>
      <Sky frame={frame} dawn={dawn}/>
      {flood ? <>
        <path d="M-50 850 L140 720 L280 820 L440 680 L600 820 L780 650 L940 790 L1140 700 L1140 1200 L-50 1200Z" fill="#182c39"/>
        <Water frame={frame}/>
        <path d="M-20 1250 Q160 1080 310 1240 T630 1230 T950 1220" fill="none" stroke="#c0d5d8" strokeWidth="25" opacity=".22"/>
        <path d="M-40 1490 Q160 1360 300 1480 T620 1470 T960 1450" fill="none" stroke="#9fc2cd" strokeWidth="14" opacity=".2"/>
        <g fill="#0b1d26"><path d="M160 1040 l-15 -180 22 -85 18 265Z"/><path d="M140 900 l-75 -65 80 28 35 -70 0 100Z"/><path d="M900 1120 l12 -220 20 -70 18 300Z"/></g>
      </> : null}
      {arkScene ? <>
        <Water frame={frame}/>
        <path d="M-30 1200 Q130 840 260 1110 T560 1090 T880 1020 T1140 1080 L1140 1460 L-30 1460Z" fill="#31596a" opacity=".85"/>
        <path d="M-30 1200 Q130 840 260 1110" fill="none" stroke="#c2d9df" strokeWidth="24" opacity=".48"/>
        <Ark frame={frame} x={560} y={1070} scale={1.18}/>
        <ellipse cx="570" cy="1370" rx="470" ry="95" fill="url(#mist)"/>
      </> : null}
      {call ? <>
        <Water frame={frame}/>
        <Mountain frame={frame}/>
        <Ark frame={frame} x={190} y={1180} scale={.7}/>
        <path d="M350 1350 Q500 1130 680 1260 T1120 1120" fill="none" stroke="#7ea7b7" strokeWidth="12" opacity=".38"/>
        <BackFigure x={280} y={1015} scale={1.15} frame={frame} action="calling"/>
        <BackFigure x={875} y={1210} scale={.62} frame={frame + 37} action="still"/>
        <path d="M300 945 Q500 850 730 990" fill="none" stroke="#c5d5d5" strokeWidth="3" strokeDasharray="12 20" opacity=".35"/>
      </> : null}
      {choice ? <>
        <Water frame={frame}/>
        <Mountain frame={frame}/>
        <path d="M-30 1530 Q220 1330 390 1460 T760 1390 T1140 1410" fill="none" stroke="#6c929e" strokeWidth="16" opacity=".3"/>
        <BackFigure x={580} y={1110} scale={.94} frame={frame} action="climbing"/>
        <path d="M520 1200 L450 1370 L560 1320 L635 1490" fill="none" stroke="#b7a28a" strokeWidth="18" opacity=".2"/>
      </> : null}
      {wave ? <>
        <Water frame={frame}/>
        <Mountain frame={frame}/>
        <Ark frame={frame} x={150} y={1240} scale={.52}/>
        <g transform={`translate(${Math.sin(frame/19)*22} ${Math.sin(frame/27)*16})`}>
          <path d="M-90 1330 C60 1130 90 950 260 870 C390 800 440 990 560 1010 C720 1040 730 850 890 900 C1030 945 1060 1120 1170 1210 L1170 1900 L-90 1900Z" fill="url(#waveFace)" stroke="#b7d4d9" strokeWidth="12"/>
          <path d="M-70 1320 C100 1110 90 970 270 875 C390 820 430 1000 560 1010" fill="none" stroke="#d6e5e3" strokeWidth="22" opacity=".78"/>
          <path d="M120 1320 Q230 1190 340 1260 T570 1280" fill="none" stroke="#d8e7e7" strokeWidth="8" opacity=".4"/>
          <ellipse cx="500" cy="1250" rx="560" ry="190" fill="url(#mist)"/>
        </g>
        {[0,1,2,3,4,5,6,7].map(i=><path key={i} d={`M${-100+i*175} ${1320+(i%3)*24} q70 -42 140 0`} fill="none" stroke="#e1f0ed" strokeWidth={5+(i%2)*3} opacity=".45"
          transform={`translate(${Math.sin(frame/11+i)*38} ${Math.cos(frame/15+i)*16})`}/>)}
      </> : null}
      {dawn ? <>
        <Mountain frame={frame} dawn/>
        <Water frame={frame} calm/>
        <Ark frame={frame} x={550} y={1290} scale={.9}/>
        <path d="M790 560 L550 1280 L900 1280 L1020 560Z" fill="#f3d1a0" opacity=".09"/>
        <path d="M720 580 L480 1320" stroke="#f4d9ae" strokeWidth="7" opacity=".2"/>
        <ellipse cx="540" cy="1380" rx="500" ry="100" fill="url(#mist)"/>
      </> : null}
      {!dawn ? <Lightning frame={frame} active={!choice || frame%90<45}/> : null}
      {!dawn ? <Rain frame={frame} count={flood?64:arkScene?52:call?38:choice?42:28}/> : null}
      <rect width="1080" height="1920" fill="url(#mist)" opacity={dawn ? .22 : .14}/>
      <rect width="1080" height="1920" fill="none" stroke="#d8e3e1" strokeOpacity=".12" strokeWidth="18"/>
    </svg>
  );
};

const Atmosphere: React.FC<{ frame: number; calm: boolean; stormy: boolean }> = ({ frame, calm, stormy }) => (
  <AbsoluteFill style={{ pointerEvents:"none", overflow:"hidden" }}>
    {Array.from({length:3},(_,i)=><div key={i} style={{position:"absolute",left:"-20%",top:`${55+i*12}%`,width:"140%",height:180,
      background:"radial-gradient(ellipse,rgba(177,211,218,.17),transparent 68%)",filter:"blur(24px)",
      transform:`translateX(${Math.sin(frame/(43+i*12))*5}%)`,opacity:calm ? .45 : .3}}/>)}
    {stormy ? <div style={{position:"absolute",inset:0,background:"#d7edff",opacity:frame%173<4?interpolate(frame%173,[0,1,3],[.2,.08,0],{extrapolateRight:"clamp"}):0}}/> : null}
  </AbsoluteFill>
);

const VisualLayers: React.FC<{ layers: VisualLayer[]; frame: number; duration: number }> = ({ layers, frame, duration }) => (
  <AbsoluteFill style={{ overflow:"hidden", pointerEvents:"none" }}>
    {layers.map((layer,index)=>{
      const progress=frame/Math.max(1,duration-1);
      const drift=layer.movement==="drift"||layer.movement==="cloud_drift"?Math.sin(frame/(38+index*9)+index)*1.8:0;
      const rise=layer.movement==="rise"?Math.sin(frame/75+index)*1.8:0;
      const pulse=layer.movement==="lightning"?(frame%91<3?interpolate(frame%91,[0,1,2],[.9,.4,.05],{extrapolateRight:"clamp"}):0):1;
      return <Img key={layer.media_path+index} src={staticFile(layer.media_path)} style={{position:"absolute",left:`${layer.x??0}%`,top:`${layer.y??0}%`,
        width:`${layer.width??100}%`,height:`${layer.height??100}%`,objectFit:"contain",opacity:(layer.opacity??1)*pulse,zIndex:layer.z_index??index+1,
        mixBlendMode:layer.blend_mode??"screen",transform:`translate3d(${drift}%,${rise}%,0) scale(${layer.movement==="slow_push_in"?1+.08*progress:1})`}}/>;
    })}
  </AbsoluteFill>
);


const SurahEndingCard: React.FC<{frame:number}> = ({frame}) => {
 const opacity=interpolate(frame,[0,18],[0,1],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
 const verses=[
  "1. Tidakkah engkau (Nabi Muhammad) memperhatikan bagaimana Tuhanmu telah bertindak terhadap pasukan bergajah?",
  "2. Bukankah Dia telah menjadikan tipu daya mereka itu sia-sia?",
  "3. Dia mengirimkan kepada mereka burung yang berbondong-bondong.",
  "4. Yang melempari mereka dengan batu dari tanah liat yang dibakar.",
  "5. Sehingga Dia menjadikan mereka seperti daun-daun yang dimakan (ulat)."
 ];
 return <AbsoluteFill style={{background:"linear-gradient(155deg,#101d29 0%,#202a2c 55%,#493b2d 100%)",justifyContent:"center",padding:"100px 74px",opacity}}>
  <div style={{position:"absolute",inset:28,border:"2px solid rgba(220,190,142,.45)",pointerEvents:"none"}}/>
  <div style={{fontFamily:"Georgia,serif",fontSize:28,letterSpacing:5,color:"#d9bd8b",textAlign:"center",marginBottom:44}}>TERJEMAHAN</div>
  <div style={{width:"100%",height:2,background:"rgba(217,189,139,.55)",marginBottom:38}}/>
  {verses.map((verse,index)=><div key={index} style={{fontFamily:"Georgia,serif",fontSize:29,lineHeight:1.34,color:"#fff8e9",marginBottom:27,textAlign:"left",textShadow:"0 2px 10px rgba(0,0,0,.5)"}}>{verse}</div>)}
  <div style={{width:"100%",height:2,background:"rgba(217,189,139,.55)",marginTop:12}}/>
 </AbsoluteFill>;
};

const SceneVisual: React.FC<{ projectId: string; title: string; scene: Scene; index: number; isLast: boolean; crossfadeIn: boolean; audio?: Props["audio"] }> = ({ projectId,title,scene,index,isLast,crossfadeIn,audio }) => {
  const frame=useCurrentFrame();
  const duration=scene.duration_frames;
  const progress=frame/Math.max(1,duration-1);
  const movement=scene.camera?.movement??"static";
  const cameraTransform=cinematicCameraTransform(movement,frame,duration);
  const fadeIn=crossfadeIn?interpolate(frame,[0,TRANSITION_FRAMES],[0,1],{easing:Easing.inOut(Easing.cubic),extrapolateLeft:"clamp",extrapolateRight:"clamp"}):1;
  // Keep the outgoing scene fully opaque; the incoming scene dissolves over it.
  const sceneOpacity=fadeIn;
  const words=(scene.narration??"").trim().split(/\s+/u).filter(Boolean);
  const alignedCues=scene.narration_cues??[];
  // Keep the latest spoken word active through timing gaps to prevent caption flicker.
  let activeCueIndex=-1;
  for(let i=0;i<alignedCues.length;i++){
    if(alignedCues[i].start_frame<=frame) activeCueIndex=i;
    else break;
  }
  const captionCue=activeCueIndex>=0?alignedCues[activeCueIndex]:undefined;
  const groupCount=Math.ceil(words.length/3);
  const fallbackGroupIndex=groupCount?Math.min(groupCount-1,Math.floor(progress*groupCount)):-1;
  const groupIndex=activeCueIndex>=0?Math.floor(activeCueIndex/3):fallbackGroupIndex;
  const caption=groupIndex>=0?words.slice(groupIndex*3,groupIndex*3+3).join(" "):"";
  const activeWord=captionCue?.highlight?.toLocaleLowerCase("id-ID").replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu,"");
  const intent=`${scene.visual.brief} ${scene.visual.mood??""} ${scene.visual.weather??""}`.toLowerCase();
  const calm=/calm|peaceful|serene|quiet|dawn|sunrise|tenang|damai|fajar|teduh/.test(intent);
  const stormy=/storm|rain|thunder|lightning|flood|tempest|badai|hujan|kilat|banjir|gelombang/.test(intent);
  const media=scene.visual.media_path;
  const isVideo=!!media&&/\.(mp4|mov|webm|m4v)$/i.test(media);
  return (
    <AbsoluteFill style={{background:"#071522",overflow:"hidden",opacity:sceneOpacity}}>
      <style>{`@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@400;500;600;700&display=swap');`}</style>
      <AbsoluteFill style={{overflow:"hidden",top:-90,bottom:"auto",height:"calc(100% + 180px)",transform:cameraTransform,transformOrigin:"center center"}}>
        {media ? (isVideo?<OffthreadVideo src={staticFile(media)} muted style={{width:"100%",height:"100%",objectFit:"cover"}}/>:<Img src={staticFile(media)} style={{width:"100%",height:"100%",objectFit:"cover"}}/>)
          : projectId === "api-yang-menjadi-dingin" ? <FireStoryArtwork sceneId={scene.scene_id} frame={frame}/> : projectId === "yang-tersembunyi-di-balik-dinding" ? <WallStoryArtwork sceneId={scene.scene_id} frame={frame}/> : projectId === "batu-dari-langit" ? (scene.scene_id.includes("ending-card") ? <SurahEndingCard frame={frame}/> : <BatuDariLangitArtwork sceneId={scene.scene_id} frame={frame} duration={duration}/>) : <SceneArtwork sceneId={scene.scene_id} frame={frame}/>}
        {scene.visual.layers?.length?<VisualLayers layers={scene.visual.layers} frame={frame} duration={duration}/>:null}
        <Atmosphere frame={frame} calm={calm} stormy={stormy}/>
      </AbsoluteFill>
      <CinematicFinish frame={frame} intensity={calm ? 0.72 : 1}/>
      <AbsoluteFill style={{justifyContent:"flex-end",alignItems:"center",padding:"0 76px 190px",background:"linear-gradient(0deg,rgba(2,8,15,.97) 0%,rgba(2,8,15,.78) 24%,rgba(2,8,15,.2) 57%,transparent 78%)"}}>
        {index===0?<div style={{fontFamily:"Georgia,serif",fontWeight:700,fontSize:64,lineHeight:1.08,color:"#fff",marginBottom:18,textShadow:"0 4px 28px rgba(0,0,0,.9)",maxWidth:920}}>{title}</div>:null}
        {/* Scene heading text intentionally hidden; keep only the opening project title. */}
        {caption?<div style={{fontFamily:"Caveat,'Segoe Print','Bradley Hand',cursive",fontSize:54,fontWeight:600,lineHeight:1.08,letterSpacing:.1,color:"#fff7e9",marginTop:18,width:"100%",maxWidth:920,textAlign:"center",alignSelf:"center",
          textShadow:"0 3px 18px rgba(0,0,0,.95)",opacity:1,whiteSpace:"normal",overflow:"hidden",maxHeight:132}}>
          {caption.split(/(\s+)/).map((part,wordIndex)=>{
            const normalized=part.trim().toLocaleLowerCase("id-ID").replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu,"");
            const highlighted=!!activeWord&&normalized===activeWord;
            return <span key={wordIndex} style={highlighted?{color:"#fff7e9",WebkitTextStroke:"1.7px #f2cf83",textShadow:"0 0 9px rgba(242,207,131,.7),0 3px 18px rgba(0,0,0,.95)"}:{}}>{part}</span>;
          })}
        </div>:null}
        {audio?.spectrum?.length&&!scene.scene_id.includes("ending-card")?<div aria-label="Spektrum audio narasi" style={{display:"flex",alignItems:"center",justifyContent:"center",gap:5,height:34,width:260,marginTop:18,opacity:.9}}>
          {(audio.spectrum[Math.min(frame,audio.spectrum.length-1)]??[]).map((level,band)=><div key={band} style={{width:5,height:Math.max(3,Math.min(32,level*32)),borderRadius:5,background:"linear-gradient(180deg,#f4d79e,#75b8c1)",boxShadow:"0 0 8px rgba(117,184,193,.35)"}}/>)}
        </div>:null}
        {index===0?<div style={{fontFamily:"Arial,sans-serif",fontSize:18,letterSpacing:3,color:"#e9d2a2",marginTop:14}}> {projectId === "api-yang-menjadi-dingin" ? "QS. AL-ANBIYA  •  68—70" : projectId === "yang-tersembunyi-di-balik-dinding" ? "QS. AL-KAHFI  •  77—82" : projectId === "batu-dari-langit" ? "QS. AL-FIL  •  1—5" : "QS. HUD  •  40—44"}</div>:null}
      </AbsoluteFill>
      
    </AbsoluteFill>
  );
};

const BrandWatermark: React.FC = () => (
  <div style={{
    position:"absolute",top:42,right:42,zIndex:1000,display:"flex",alignItems:"center",gap:9,
    padding:"7px 12px 7px 8px",borderRadius:24,
    background:"rgba(4,13,24,.48)",border:"1px solid rgba(255,255,255,.18)",
    boxShadow:"0 2px 12px rgba(0,0,0,.22)",opacity:.82,pointerEvents:"none",
  }}>
    <svg width="25" height="25" viewBox="0 0 32 32" aria-label="Facebook" role="img" style={{display:"block",flexShrink:0}}>
      <circle cx="16" cy="16" r="16" fill="#1877F2"/>
      <path d="M18.2 27V17.3h3.25l.49-3.78H18.2v-2.41c0-1.1.31-1.85 1.88-1.85h2.01V5.88c-.35-.05-1.55-.15-2.95-.15-2.92 0-4.92 1.78-4.92 5.05v2.74h-3.3v3.78h3.3V27Z" fill="#fff"/>
    </svg>
    <span style={{fontFamily:"Arial,sans-serif",fontSize:18,fontWeight:700,letterSpacing:.15,color:"#fff",textShadow:"0 1px 4px rgba(0,0,0,.6)"}}>Bedah Ilmu</span>
  </div>
);

export const VideoComposition: React.FC<Props> = ({project_id: propsProjectId,title: propsTitle,scenes,audio}) => {
  const frame=useCurrentFrame();
  const {durationInFrames}=useVideoConfig();
  const timeline=sceneStartFrames(scenes);
  const sequences=scenes.map((scene,index)=>{
    const from=timeline.starts[index];
    return <Sequence key={scene.scene_id} from={from} durationInFrames={scene.duration_frames}>
      <SceneVisual projectId={propsProjectId} title={propsTitle} scene={scene} index={index} isLast={index===scenes.length-1} crossfadeIn={index>0&&scenes[index-1].transition_out==="fade"} audio={audio}/>
      {(scene.audio_cues??[]).map((cue,i)=><Sequence key={scene.scene_id+"-sfx-"+i} from={cue.start_frame}
        durationInFrames={cue.duration_frames??Math.max(1,scene.duration_frames-cue.start_frame)}>
        <Audio src={staticFile(cue.media_path)} volume={cue.volume}/>
      </Sequence>)}
    </Sequence>;
  });
  const narrationVolume=(f:number)=>interpolate(f,[0,12,durationInFrames-12,durationInFrames],[0,1,1,.98],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  return <AbsoluteFill style={{background:"#030914"}}>
    {sequences}
    <BrandWatermark/>
    {audio?.narration_path?<Audio src={staticFile(audio.narration_path)} volume={narrationVolume}/>:null}
    {audio?.music_path?<Audio src={staticFile(audio.music_path)} volume={.12}/>:null}
    <AbsoluteFill style={{pointerEvents:"none",border:"2px solid rgba(198,168,120,.16)"}}/>
  </AbsoluteFill>;
};
