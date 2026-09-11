import React from 'react';
import {Composition, Folder} from 'remotion';
import {DailyWordFlashcard} from './components/DailyWordFlashcard';
import {words, type Accent} from './data/words';

const accents: Accent[] = ['US', 'UK'];

export const RemotionRoot: React.FC = () => (
  <>
    <Folder name="Daily-English-Flashcards">
      {words.flatMap((entry) =>
        accents.map((accent) => (
          <Composition
            key={`${entry.slug}-${accent}`}
            id={`Word-${entry.slug}-${accent}`}
            component={DailyWordFlashcard}
            durationInFrames={600}
            fps={30}
            width={1080}
            height={1920}
            defaultProps={{entry, accent, brandName: 'DAILY ENGLISH'}}
          />
        )),
      )}
    </Folder>
  </>
);
