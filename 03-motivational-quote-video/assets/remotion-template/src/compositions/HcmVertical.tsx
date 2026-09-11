import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Grain, WordReveal, reveal} from '../shared';
import {DISPLAY_SERIF, LocalFonts} from '../fonts';

const lines = [
  {text: 'KHÔNG CÓ VIỆC GÌ KHÓ', start: 120},
  {text: 'CHỈ SỢ LÒNG KHÔNG BỀN', start: 185},
  {text: 'ĐÀO NÚI VÀ LẤP BIỂN', start: 250},
  {text: 'QUYẾT CHÍ ẮT LÀM NÊN', start: 315},
];

export const HcmVertical: React.FC = () => {
  const frame = useCurrentFrame();
  const camera = interpolate(frame, [0, 600], [1.06, 1.14], {extrapolateRight: 'clamp'});
  const introOut = interpolate(frame, [88, 116], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const quoteIn = reveal(frame, 116, 14);
  const quoteOut = interpolate(frame, [420, 452], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const outro = reveal(frame, 444, 20);
  const musicVolume = (f: number) => {
    const fadeIn = interpolate(f, [0, 18], [0, 0.2], {extrapolateRight: 'clamp'});
    const lift = interpolate(f, [532, 570], [0.2, 0.34], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const fadeOut = interpolate(f, [570, 599], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return (f < 532 ? fadeIn : lift) * fadeOut;
  };

  return (
    <AbsoluteFill style={{backgroundColor: '#0d1714', color: '#f7f0df', fontFamily: 'Segoe UI, Arial, sans-serif'}}>
      <LocalFonts />
      <Img
        src={staticFile('images/hcm-mountain-road.png')}
        style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${camera})`}}
      />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(7,15,14,.72) 0%, rgba(7,15,14,.18) 48%, rgba(7,15,14,.78) 100%)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(circle at 25% 25%, rgba(244,189,100,.18), transparent 42%)'}} />

      <div style={{position: 'absolute', top: 96, left: 74, right: 74, display: 'flex', justifyContent: 'space-between', fontSize: 22, fontWeight: 700, letterSpacing: 4, opacity: 0.72}}>
        <span>MỖI NGÀY MỘT ĐỘNG LỰC</span><span>01</span>
      </div>

      <div style={{position: 'absolute', top: 230, left: 76, right: 76, opacity: introOut}}>
        <div style={{fontSize: 31, letterSpacing: 3, fontWeight: 700, color: '#f4bd64', marginBottom: 24}}>KHI MỌI THỨ DƯỜNG NHƯ</div>
        <div style={{fontFamily: DISPLAY_SERIF, fontSize: 112, fontWeight: 700, lineHeight: 0.95, letterSpacing: -3}}>
          KHÔNG THỂ
        </div>
        <div style={{marginTop: 34, width: 150, height: 5, background: '#f4bd64', transformOrigin: 'left', transform: `scaleX(${reveal(frame, 30, 28)})`}} />
      </div>

      <div style={{position: 'absolute', top: 205, left: 68, right: 68, opacity: quoteIn * quoteOut}}>
        <div style={{fontFamily: DISPLAY_SERIF, fontSize: 112, color: '#f4bd64', height: 96}}>“</div>
        {lines.map((line, index) => {
          const p = reveal(frame, line.start, 18);
          return (
            <div key={line.text} style={{marginTop: index === 0 ? 0 : 28, opacity: p, transform: `translateY(${(1 - p) * 26}px)`, fontSize: index === 3 ? 59 : 54, lineHeight: 1.08, fontWeight: 850, letterSpacing: -1.3, textShadow: '0 4px 28px rgba(0,0,0,.5)'}}>
              {line.text}
              <div style={{height: 4, width: index === 3 ? '100%' : '32%', marginTop: 14, background: index === 3 ? '#f4bd64' : 'rgba(247,240,223,.5)', transformOrigin: 'left', transform: `scaleX(${p})`}} />
            </div>
          );
        })}
      </div>

      <div style={{position: 'absolute', left: 72, right: 72, bottom: 192, opacity: quoteIn * quoteOut}}>
        <div style={{fontSize: 31, fontWeight: 800, letterSpacing: 2, color: '#f4bd64'}}>CHỦ TỊCH HỒ CHÍ MINH</div>
        <div style={{fontSize: 22, marginTop: 9, opacity: 0.76}}>Khuyên thanh niên, Nà Tu, 1951</div>
      </div>

      <div style={{position: 'absolute', left: 72, right: 72, bottom: 250, opacity: outro, transform: `translateY(${(1 - outro) * 24}px)`}}>
        <div style={{fontFamily: DISPLAY_SERIF, fontSize: 68, fontWeight: 700, lineHeight: 1.08}}>Khó khăn không quyết định giới hạn của bạn.</div>
        <div style={{marginTop: 28, fontSize: 34, lineHeight: 1.35, color: '#f4bd64', fontWeight: 700}}>Sự bền lòng mới quyết định bạn đi được bao xa.</div>
      </div>

      <Grain />
      <Sequence from={18}>
        <Audio src={staticFile('audio/hcm-voice-anh-khoi.mp3')} volume={1} />
      </Sequence>
      <Audio src={staticFile('audio/hcm-music-v2.mp3')} volume={musicVolume} />
    </AbsoluteFill>
  );
};
