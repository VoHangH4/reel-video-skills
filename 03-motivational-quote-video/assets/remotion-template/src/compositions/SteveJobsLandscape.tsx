import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Grain, WordReveal, reveal} from '../shared';
import {DISPLAY_SERIF, LocalFonts} from '../fonts';

const dots = [
  [170, 824], [310, 744], [472, 680], [637, 626], [803, 575], [966, 534], [1125, 486], [1286, 420], [1433, 342], [1574, 260],
];

export const SteveJobsLandscape: React.FC = () => {
  const frame = useCurrentFrame();
  const camera = interpolate(frame, [0, 750], [1.03, 1.1], {extrapolateRight: 'clamp'});
  const introOut = interpolate(frame, [132, 165], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const quoteIn = reveal(frame, 153, 24);
  const quoteOut = interpolate(frame, [585, 615], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const outro = reveal(frame, 600, 22);
  const pathProgress = reveal(frame, 170, 210);
  const musicVolume = (f: number) => {
    const fadeIn = interpolate(f, [0, 18], [0, 0.15], {extrapolateRight: 'clamp'});
    const lift = interpolate(f, [690, 718], [0.15, 0.24], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const fadeOut = interpolate(f, [720, 749], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return (f < 690 ? fadeIn : lift) * fadeOut;
  };

  return (
    <AbsoluteFill style={{backgroundColor: '#07101c', color: '#f4f1e9', fontFamily: 'Segoe UI, Arial, sans-serif'}}>
      <LocalFonts />
      <Img src={staticFile('images/steve-jobs-dots.png')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${camera})`}} />
      <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(4,10,18,.93) 0%, rgba(4,10,18,.72) 43%, rgba(4,10,18,.1) 78%, rgba(4,10,18,.38) 100%)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(4,10,18,.65), transparent 46%)'}} />

      <div style={{position: 'absolute', left: 92, right: 92, top: 62, display: 'flex', justifyContent: 'space-between', fontSize: 20, letterSpacing: 4, fontWeight: 700, opacity: 0.72}}>
        <span>GÓC NHÌN THAY ĐỔI CON ĐƯỜNG</span><span>02</span>
      </div>

      <div style={{position: 'absolute', left: 108, top: 205, width: 850, opacity: introOut}}>
        <div style={{fontSize: 27, letterSpacing: 4, color: '#f4bd64', fontWeight: 800, marginBottom: 22}}>KHI BẠN CHƯA HIỂU</div>
        <div style={{fontFamily: DISPLAY_SERIF, fontSize: 92, lineHeight: 1.02, fontWeight: 700, letterSpacing: -2}}>VÌ SAO MÌNH<br />ĐANG ĐI CON ĐƯỜNG NÀY</div>
      </div>

      <svg width="1920" height="1080" style={{position: 'absolute', inset: 0, opacity: 0.48 * quoteIn * quoteOut}}>
        <polyline points={dots.map((d) => d.join(',')).join(' ')} fill="none" stroke="#f4bd64" strokeWidth="3" strokeDasharray="2100" strokeDashoffset={2100 * (1 - pathProgress)} />
        {dots.map(([x, y], i) => {
          const p = reveal(frame, 175 + i * 20, 12);
          return <circle key={`${x}-${y}`} cx={x} cy={y} r={7 + p * 5} fill="#ffd78e" opacity={p} />;
        })}
      </svg>

      <div style={{position: 'absolute', left: 108, top: 170, width: 990, opacity: quoteIn * quoteOut}}>
        <div style={{fontFamily: DISPLAY_SERIF, fontSize: 84, color: '#f4bd64', height: 82}}>“</div>
        <div style={{fontFamily: DISPLAY_SERIF, fontSize: 63, lineHeight: 1.18, fontWeight: 700, letterSpacing: -0.8}}>
          <WordReveal start={180}>Bạn không thể nối những điểm</WordReveal><br />
          <WordReveal start={250}>khi nhìn về phía trước.</WordReveal><br />
          <span style={{display: 'block', height: 20}} />
          <WordReveal start={330}>Bạn chỉ có thể nối chúng</WordReveal><br />
          <WordReveal start={405} accent>khi nhìn lại.</WordReveal>
        </div>
        <div style={{marginTop: 40, fontSize: 30, lineHeight: 1.42, width: 790, opacity: reveal(frame, 470, 20)}}>
          Vì vậy, hãy tin rằng những điểm ấy rồi sẽ kết nối trong tương lai.
        </div>
        <div style={{marginTop: 34, fontSize: 24, letterSpacing: 2, fontWeight: 800, color: '#f4bd64'}}>STEVE JOBS</div>
        <div style={{marginTop: 7, fontSize: 18, opacity: 0.68}}>Stanford Commencement, 2005</div>
      </div>

      <div style={{position: 'absolute', left: 108, top: 310, width: 960, opacity: outro, transform: `translateY(${(1 - outro) * 22}px)`}}>
        <div style={{fontFamily: DISPLAY_SERIF, fontSize: 76, lineHeight: 1.08, fontWeight: 700}}>Hôm nay có thể<br />chưa rõ ràng.</div>
        <div style={{marginTop: 30, width: 690, fontSize: 33, lineHeight: 1.42, color: '#f4bd64', fontWeight: 650}}>Nhưng mỗi trải nghiệm đều có thể trở thành một phần của con đường.</div>
      </div>

      <Grain opacity={0.075} />
      <Sequence from={18}><Audio src={staticFile('audio/steve-jobs-voice-anh-khoi.mp3')} volume={1} /></Sequence>
      <Audio src={staticFile('audio/steve-jobs-driving-ambition.mp3')} volume={musicVolume} />
    </AbsoluteFill>
  );
};
