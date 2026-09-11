import {mkdirSync} from 'node:fs';
import {spawnSync} from 'node:child_process';

const reviewWords = ['resilient', 'curious', 'achieve'];
const accent = 'US';
const remotionCli = 'node_modules/@remotion/cli/remotion-cli.js';
const python = process.platform === 'win32' ? 'python.exe' : 'python';

mkdirSync('output/review', {recursive: true});

for (const word of reviewWords) {
  const composition = `Word-${word}-${accent}`;
  const output = `output/review/${word}-${accent.toLowerCase()}.mp4`;
  console.log(`Rendering ${composition} -> ${output}`);

  const render = spawnSync(
    process.execPath,
    [remotionCli, 'render', 'src/index.ts', composition, output, '--codec=h264', '--crf=18', '--audio-bitrate=192k'],
    {stdio: 'inherit'},
  );
  if (render.error) throw render.error;
  if (render.status !== 0) process.exit(render.status ?? 1);

  const qa = spawnSync(
    python,
    ['scripts/qa_video.py', '--video', output, '--word', word, '--accent', accent],
    {stdio: 'inherit'},
  );
  if (qa.error) throw qa.error;
  if (qa.status !== 0) process.exit(qa.status ?? 1);
}
