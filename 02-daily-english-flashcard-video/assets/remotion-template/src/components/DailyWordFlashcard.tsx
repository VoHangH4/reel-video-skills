import React from 'react';
import {Audio} from '@remotion/media';
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import type {Accent, WordEntry} from '../data/words';

type Props = {
  entry: WordEntry;
  accent: Accent;
  brandName: string;
};

const font = 'Arial, "Segoe UI", sans-serif';

const pop = (frame: number, fps: number, delay = 0) =>
  spring({frame: frame - delay, fps, config: {damping: 16, stiffness: 120, mass: 0.8}});

const Waveform: React.FC<{active: boolean}> = ({active}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{height: 72, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10}}>
      {Array.from({length: 18}).map((_, i) => {
        const pulse = active ? 18 + Math.abs(Math.sin(frame * 0.32 + i * 0.8)) * 48 : 14;
        return <div key={i} style={{width: 9, height: pulse, borderRadius: 20, background: 'currentColor', opacity: 0.9}} />;
      })}
    </div>
  );
};

const Speaker: React.FC<{accent: Accent}> = ({accent}) => (
  <span style={{display: 'inline-flex', alignItems: 'center', gap: 12, padding: '12px 22px', borderRadius: 999, background: 'rgba(255,255,255,.16)', fontSize: 30, fontWeight: 800}}>
    <span style={{display: 'inline-grid', placeItems: 'center', width: 46, height: 32, borderRadius: 8, background: '#fff', color: '#172033', fontSize: 18, fontWeight: 950}}>{accent}</span>
    {accent === 'US' ? 'US English' : 'UK English'}
  </span>
);

export const DailyWordFlashcard: React.FC<Props> = ({entry, accent, brandName}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const [primary, secondary] = entry.colors;
  const imageSrc = entry.image ? staticFile(entry.image) : null;
  const intro = pop(frame, fps, 3);
  const cardY = interpolate(intro, [0, 1], [90, 0]);
  const exampleProgress = interpolate(frame, [285, 420], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const replayOpacity = interpolate(frame, [480, 500, 570, 599], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const backgroundVolume = (audioFrame: number) => {
    const fadeIn = interpolate(audioFrame, [0, 24], [0, 0.22], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const fadeOut = interpolate(audioFrame, [555, 599], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const voiceIsActive = (audioFrame >= 30 && audioFrame <= 110) || (audioFrame >= 275 && audioFrame <= 440);
    return fadeIn * fadeOut * (voiceIsActive ? 0.3 : 1);
  };

  return (
    <AbsoluteFill style={{fontFamily: font, color: '#fff', overflow: 'hidden', background: `linear-gradient(155deg, ${primary} 0%, ${secondary} 48%, #07111f 115%)`}}>
      {imageSrc && (
        <Img
          src={imageSrc}
          style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'center', opacity: 0.5, transform: `scale(${1.035 + frame * 0.000025})`}}
        />
      )}
      <div style={{position: 'absolute', inset: 0, background: imageSrc ? 'linear-gradient(180deg, rgba(4,8,14,.5) 0%, rgba(4,8,14,.7) 42%, rgba(4,8,14,.94) 100%)' : 'transparent'}} />
      <div style={{position: 'absolute', width: 760, height: 760, borderRadius: '50%', background: 'rgba(255,255,255,.045)', top: -310, right: -270}} />

      <div style={{position: 'absolute', inset: '68px 70px auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
        <div style={{fontSize: 27, fontWeight: 900, letterSpacing: 4}}>{brandName}</div>
        <div style={{fontSize: 25, fontWeight: 700, opacity: 0.82}}>MỖI NGÀY 1 TỪ</div>
      </div>

      <div style={{position: 'absolute', top: 164, left: 70, right: 70, opacity: intro, transform: `translateY(${cardY}px)`}}>
        <div style={{fontSize: 32, fontWeight: 800, opacity: 0.78, marginBottom: 20}}>TỪ VỰNG HÔM NAY</div>
        <div style={{fontSize: entry.word.length > 10 ? 118 : 142, lineHeight: 1, fontWeight: 950, letterSpacing: -6, textShadow: '0 12px 40px rgba(0,0,0,.22)'}}>{entry.word}</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 22, marginTop: 28}}>
          <Speaker accent={accent} />
          <span style={{fontSize: 34, fontWeight: 700, opacity: 0.88}}>{entry.partOfSpeech}</span>
        </div>
        <div style={{fontSize: 48, fontWeight: 650, marginTop: 34}}>{entry.ipa[accent]}</div>
        <Waveform active={frame >= 36 && frame < 105} />
      </div>

      <Audio src={staticFile('audio/music/bright-learning-bed.wav')} volume={backgroundVolume} />

      <Sequence from={36} durationInFrames={90}>
        <Audio src={staticFile(`audio/${entry.slug}/${accent.toLowerCase()}-word.mp3`)} volume={1} />
      </Sequence>

      <div style={{position: 'absolute', top: 720, left: 70, right: 70, padding: '38px 44px', borderRadius: 38, background: 'rgba(255,255,255,.95)', color: '#121826', boxShadow: '0 28px 90px rgba(0,0,0,.18)', opacity: interpolate(frame, [95, 120], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), transform: `translateY(${interpolate(frame, [95, 125], [45, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}px)`}}>
        <div style={{fontSize: 27, fontWeight: 900, color: primary, letterSpacing: 2}}>NGHĨA TIẾNG VIỆT</div>
        <div style={{fontSize: 45, fontWeight: 800, lineHeight: 1.3, marginTop: 14}}>{entry.meaning}</div>
      </div>

      <div style={{position: 'absolute', top: 985, left: 70, width: 940, height: 350, borderRadius: 42, background: 'rgba(7,17,31,.52)', border: '1px solid rgba(255,255,255,.2)', overflow: 'hidden', boxShadow: '0 30px 80px rgba(0,0,0,.32)', opacity: interpolate(frame, [165, 190], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
        {imageSrc ? (
          <>
            <Img src={imageSrc} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: entry.imageFocus ?? 'center', transform: `scale(${1.02 + Math.sin(frame / 80) * 0.012})`}} />
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(90deg, rgba(4,8,14,.82) 0%, rgba(4,8,14,.38) 58%, rgba(4,8,14,.08) 100%)'}} />
            <div style={{position: 'absolute', left: 44, bottom: 38}}>
              <div style={{fontSize: 22, fontWeight: 850, opacity: 0.72, letterSpacing: 2.5}}>VISUAL MEMORY</div>
              <div style={{fontSize: 43, lineHeight: 1.15, fontWeight: 900, marginTop: 10, textShadow: '0 4px 20px rgba(0,0,0,.4)'}}>{entry.visualLabel}</div>
            </div>
          </>
        ) : (
          <div style={{height: '100%', display: 'flex', alignItems: 'center', padding: '38px 48px', boxSizing: 'border-box'}}>
            <div style={{fontSize: 150, width: 230, textAlign: 'center', transform: `scale(${1 + Math.sin(frame / 18) * 0.035})`}}>{entry.emoji}</div>
            <div>
              <div style={{fontSize: 28, fontWeight: 800, opacity: 0.65}}>HÌNH ẢNH GỢI NHỚ</div>
              <div style={{fontSize: 43, lineHeight: 1.2, fontWeight: 900, marginTop: 12}}>{entry.visualLabel}</div>
            </div>
          </div>
        )}
      </div>

      <div style={{position: 'absolute', top: 1385, left: 70, right: 70, opacity: interpolate(frame, [250, 280], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
        <div style={{fontSize: 27, fontWeight: 900, opacity: 0.68, letterSpacing: 2}}>VÍ DỤ</div>
        <div style={{fontSize: 47, fontWeight: 850, lineHeight: 1.28, marginTop: 15}}>{entry.example}</div>
        <div style={{height: 7, borderRadius: 99, background: 'rgba(255,255,255,.22)', marginTop: 22, overflow: 'hidden'}}>
          <div style={{height: '100%', width: `${exampleProgress * 100}%`, background: '#fff', borderRadius: 99}} />
        </div>
        <div style={{fontSize: 31, lineHeight: 1.35, opacity: 0.78, marginTop: 20}}>{entry.translation}</div>
      </div>

      <Sequence from={285} durationInFrames={155}>
        <Audio src={staticFile(`audio/${entry.slug}/${accent.toLowerCase()}-example.mp3`)} volume={1} />
      </Sequence>

      <div style={{position: 'absolute', left: 70, right: 70, bottom: 76, display: 'flex', alignItems: 'center', justifyContent: 'space-between', opacity: replayOpacity}}>
        <div style={{fontSize: 30, fontWeight: 900}}>BẠN ĐỌC LẠI NHÉ!</div>
        <div style={{fontSize: 25, opacity: 0.72}}>Lưu video để ôn tập</div>
      </div>
    </AbsoluteFill>
  );
};
