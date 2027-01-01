/* Transcription de la voix enregistrée au doublage, sur le téléphone : rien n'est envoyé. Travailleur (module) lancé par index.html.
   Modèle : stt_en_conformer_ctc_small (NVIDIA NeMo, version ONNX de k2-fsa/sherpa-onnx, int8). Moteur : onnxruntime-web 1.31.1. moteur-1.bin et modele-1.bin sont compressés en gzip.
   Choisi plutôt que Whisper : il écrit ce qu'il entend, sans refaire la phrase. Même calcul que tools/parole.py.
   Reçoit {moteur, modele, jetons} une fois, puis {x : son mono 16 kHz} ; répond {pret} puis {t, ms}, ou {err}. */
import * as ort from './ort.mjs';
const HZ=16000,L=400,PAS=160,N=512,B=80;let S=null,J=null;
const deplie=b=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
const fen=Float64Array.from({length:L},(_,i)=>Math.pow(.5-.5*Math.cos(2*Math.PI*i/(L-1)),.85));
const mel=f=>1127*Math.log(1+f/700),m0=mel(20),pas=(mel(HZ/2)-m0)/(B+1);
const bancs=Array.from({length:B},(_,b)=>{const g=m0+b*pas,c=g+pas,d=c+pas,w=[];for(let i=0;i<N/2;i++){const m=mel(i*HZ/N);if(m>g&&m<d)w.push([i,m<=c?(m-g)/pas:(d-m)/pas])}return w});
function fft(re,im){for(let i=1,j=0;i<N;i++){let b=N>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){[re[i],re[j]]=[re[j],re[i]];[im[i],im[j]]=[im[j],im[i]]}}
for(let n=2;n<=N;n<<=1){const a=-2*Math.PI/n,h=n>>1;for(let k=0;k<h;k++){const c=Math.cos(a*k),s=Math.sin(a*k);for(let i=k;i<N;i+=n){const j=i+h,x=re[j]*c-im[j]*s,y=re[j]*s+im[j]*c;re[j]=re[i]-x;im[j]=im[i]-y;re[i]+=x;im[i]+=y}}}}
// Énergies par bande (Kaldi : fenêtre de Povey, bords en miroir), centrées et réduites bande par bande
function bandes(x){const T=Math.floor((x.length+PAS/2)/PAS),F=new Float32Array(B*T),re=new Float64Array(N),im=new Float64Array(N),n=x.length;
const lit=i=>{while(i<0||i>=n)i=i<0?-i-1:2*n-1-i;return x[i]*32768};
for(let t=0;t<T;t++){const d=Math.floor(PAS*(t+.5)-L/2);re.fill(0);im.fill(0);let m=0;for(let i=0;i<L;i++)m+=re[i]=lit(d+i);m/=L;for(let i=0;i<L;i++)re[i]-=m;
for(let i=L-1;i>0;i--)re[i]-=.97*re[i-1];re[0]-=.97*re[0];for(let i=0;i<L;i++)re[i]*=fen[i];fft(re,im);
for(let b=0;b<B;b++){let e=0;for(const[i,w]of bancs[b])e+=w*(re[i]*re[i]+im[i]*im[i]);F[b*T+t]=Math.log(Math.max(e,1.1920929e-7))}}
for(let b=0;b<B;b++){const v=F.subarray(b*T,b*T+T);let m=0,q=0;for(const a of v)m+=a;m/=T;for(const a of v)q+=(a-m)**2;q=Math.sqrt(q/T)+1e-5;for(let t=0;t<T;t++)v[t]=(v[t]-m)/q}return[F,T]}
async function texte(x){const[F,T]=bandes(x),e={[S.inputNames[0]]:new ort.Tensor('float32',F,[1,B,T]),[S.inputNames[1]]:new ort.Tensor('int64',BigInt64Array.of(BigInt(T)),[1])},r=(await S.run(e))[S.outputNames[0]],[,n,V]=r.dims,d=r.data;
let o='',avant=V-1;for(let t=0;t<n;t++){let k=0;for(let i=1;i<V;i++)if(d[t*V+i]>d[t*V+k])k=i;if(k!==avant&&k!==V-1)o+=J[k];avant=k}return o.replace(/▁/g,' ').trim()}
onmessage=async({data:m})=>{try{if(m.modele){const t=performance.now();J=m.jetons;ort.env.wasm.numThreads=1;ort.env.wasm.wasmBinary=await deplie(m.moteur);S=await ort.InferenceSession.create(new Uint8Array(await deplie(m.modele)),{executionProviders:['wasm']});await texte(new Float32Array(3*HZ));postMessage({pret:Math.round(performance.now()-t)})}
else{const t=performance.now(),r=await texte(m.x);postMessage({t:r,ms:Math.round(performance.now()-t)})}}catch(e){postMessage({err:e.name+', '+e.message})}};
