import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export const reveal = (frame: number, start: number, duration = 18) =>
  interpolate(frame, [start, start + duration], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

export const WordReveal: React.FC<{
  children: React.ReactNode;
  start: number;
  accent?: boolean;
}> = ({children, start, accent = false}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame: frame - start, fps, config: {damping: 18, stiffness: 140}});
  return (
    <span
      style={{
        display: 'inline-block',
        opacity: enter,
        transform: `translateY(${(1 - enter) * 34}px)`,
        color: accent ? '#f4bd64' : 'inherit',
      }}
    >
      {children}
    </span>
  );
};

export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.09}) => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      opacity,
      mixBlendMode: 'soft-light',
      backgroundImage:
        'url("data:image/svg+xml,%3Csvg viewBox=%270 0 180 180%27 xmlns=%27http://www.w3.org/2000/svg%27%3E%3Cfilter id=%27n%27%3E%3CfeTurbulence type=%27fractalNoise%27 baseFrequency=%270.8%27 numOctaves=%273%27 stitchTiles=%27stitch%27/%3E%3C/filter%3E%3Crect width=%27100%25%27 height=%27100%25%27 filter=%27url(%23n)%27 opacity=%270.5%27/%3E%3C/svg%3E")',
      pointerEvents: 'none',
    }}
  />
);
