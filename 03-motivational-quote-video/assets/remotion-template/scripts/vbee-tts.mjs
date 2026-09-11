import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {dirname, resolve} from 'node:path';

const [, , inputArg, outputArg] = process.argv;
if (!inputArg || !outputArg) throw new Error('Usage: node scripts/vbee-tts.mjs <input.txt> <output.mp3>');
const appId = process.env.VBEE_APP_ID;
const accessToken = process.env.VBEE_ACCESS_TOKEN;
const voiceCode = process.env.VBEE_VOICE_CODE;
if (!appId || !accessToken || !voiceCode) throw new Error('Set VBEE_APP_ID, VBEE_ACCESS_TOKEN, and a confirmed VBEE_VOICE_CODE.');
const inputPath = resolve(inputArg);
const outputPath = resolve(outputArg);
const narration = (await readFile(inputPath, 'utf8')).trim();
const headers = {'Content-Type': 'application/json', Authorization: `Bearer ${accessToken}`, 'App-Id': appId};
const createResponse = await fetch('https://api.vbee.vn/v1/tts', {
  method: 'POST', headers,
  body: JSON.stringify({
    text: narration, mode: 'async',
    voiceCode,
    outputFormat: 'mp3', bitrate: 128,
    speed: Number(process.env.VBEE_SPEED ?? 0.93), sampleRate: 22050,
    clientPause: {majorBreak: 0.45, mediumBreak: 0.28, paragraphBreak: 0.55, sentenceBreak: 0.46},
    webhookUrl: 'https://api.vbee.vn/v1/tts/callback-unused',
  }),
});
const createText = await createResponse.text();
if (!createResponse.ok) throw new Error(`Vbee request failed (${createResponse.status}): ${createText}`);
const {requestId} = JSON.parse(createText);
let result;
for (let attempt = 0; attempt < 90; attempt += 1) {
  await new Promise((resolveDelay) => setTimeout(resolveDelay, 1000));
  const pollResponse = await fetch(`https://api.vbee.vn/v1/tts/requests/${requestId}`, {headers});
  result = await pollResponse.json();
  if (result.status === 'COMPLETED' || result.status === 'FAILED') break;
}
if (result?.status !== 'COMPLETED' || !result.audioLink) throw new Error(`Vbee synthesis did not complete: ${result?.status}`);
const audioResponse = await fetch(result.audioLink);
await mkdir(dirname(outputPath), {recursive: true});
await writeFile(outputPath, Buffer.from(await audioResponse.arrayBuffer()));
console.log(`Vbee narration saved: ${outputPath}`);
