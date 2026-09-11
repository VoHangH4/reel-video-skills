import React, {useEffect, useState} from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';

export const DISPLAY_SERIF = 'Spectral Local, serif';

export const LocalFonts: React.FC = () => {
  const [handle] = useState(() => delayRender('Loading Vietnamese display fonts'));

  useEffect(() => {
    const regular = new FontFace(
      'Spectral Local',
      `url(${staticFile('fonts/Spectral-Regular.ttf')})`,
      {style: 'normal', weight: '400'},
    );
    const bold = new FontFace(
      'Spectral Local',
      `url(${staticFile('fonts/Spectral-Bold.ttf')})`,
      {style: 'normal', weight: '700'},
    );

    Promise.all([regular.load(), bold.load()])
      .then((fonts) => {
        const fontSet = document.fonts as unknown as {
          add: (font: FontFace) => void;
        };
        fonts.forEach((font) => fontSet.add(font));
        continueRender(handle);
      })
      .catch((error) => cancelRender(error));
  }, [handle]);

  return null;
};
