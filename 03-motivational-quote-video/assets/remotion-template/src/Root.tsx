import React from 'react';
import {Composition} from 'remotion';
import {HcmVertical} from './compositions/HcmVertical';
import {SteveJobsLandscape} from './compositions/SteveJobsLandscape';

export const Root: React.FC = () => (
  <>
    <Composition
      id="Quote-HCM-Vertical"
      component={HcmVertical}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={600}
    />
    <Composition
      id="Quote-SteveJobs-Landscape"
      component={SteveJobsLandscape}
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={750}
    />
  </>
);
