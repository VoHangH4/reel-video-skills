import {mkdirSync} from 'node:fs';
import {spawnSync} from 'node:child_process';

const words = ['resilient', 'curious', 'achieve', 'confident', 'generous', 'focus', 'grateful', 'improve', 'opportunity', 'sustainable'];
const accents = ['US', 'UK'];
const remotionCli = 'node_modules/@remotion/cli/remotion-cli.js';
mkdirSync('output', {recursive: true});

for (const word of words) {
  for (const accent of accents) {
    const id = `Word-${word}-${accent}`;
    const output = `output/${word}-${accent.toLowerCase()}.mp4`;
    console.log(`Rendering ${id} -> ${output}`);
    const result = spawnSync(
      process.execPath,
      [remotionCli, 'render', 'src/index.ts', id, output, '--codec=h264', '--crf=18', '--audio-bitrate=192k'],
      {stdio: 'inherit'},
    );
    if (result.error) throw result.error;
    if (result.status !== 0) process.exit(result.status ?? 1);
  }
}
