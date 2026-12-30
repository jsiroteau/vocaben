/* Calage d'une série : module TEMPORAIRE. 1. Analyse du son, sans rien écouter. 2. Quelques répliques à l'oreille, déjà recalées par l'analyse. 3. Un texte à copier pour Claude.
   Ne change aucun réglage ni aucune scène. Clés : or_cal-<clé> (résultats), base IndexedDB « oreille-son3 » (volumes). temps-<clé>.json : temps des sous-titres, sans aucun texte.
   Séries : objet SERIES ; un fichier de temps par série (unités de 0,05 s : début en écart avec le précédent, durée). Boutons dans Réglages : data-a="cal-<clé>".
   Pour le retirer : supprimer calage.js et temps-*.json et, dans index.html, tout ce qui porte le mot « sonde » (repéré par CALAGE). */
window.SONDE=((O,CLE)=>{
// LISTE : scènes déjà recalées dans le lot, à confirmer seulement (aucune analyse, décalage compté à partir du lot)
// Clé : [identifiant, nom, épisodes à traiter (tous si absent), clé des résultats, clé du premier passage (ses réponses servent de repères), répliques par épisode]
const SERIES={gw:['the-good-wife','The Good Wife',[4,6,10,11,12,13,14,18,21,22,23],'cal-gw2',,,'a-mortgage-1 moral-1 blocks-2 convict-v-2 to-complain-2 to-behave-2 naked-1 to-devote-sth-to-1 reward-2 amazed-1 a-computer-1 a-hinge-1 belongings-1 take-aim-at-1 handle-gerer-2 to-trade-echanger-1 issue-2 dependable-1 taunt-1 a-salary-2 to-share-1 regarding-1 testimony-2 a-lawsuit-2'.split(' ')]},[G,NOM,QUE,STOCK,AVANT,NB,LISTE]=SERIES[CLE],TEMPS=`temps-${CLE}.json?v=2`;
const{$,esc,get,put,pl}=O,box=$('sonde'),r1=x=>Math.round(x*10)/10,num=e=>+e.split('e').pop();
let D=get(STOCK,{}),R=D.r||{},J=D.j||{},T=null,enRoute=false,arret=false,etape='',verrou=null,cur=null,t0=0;const actif=()=>!box.hidden&&O.actif()===CLE,sauve=()=>put(STOCK,{r:R,j:J});
const scenes=()=>O.W().flatMap(w=>w.sc).filter(s=>s.ep.startsWith(G)&&(!QUE||QUE.includes(num(s.ep)))),eps=()=>[...new Set(scenes().map(s=>s.ep))].sort((a,b)=>num(a)-num(b)),dispo=()=>eps().filter(e=>O.has({id:'',ep:e}));
if(LISTE)for(const e of eps())R[e]??={info:{pistes:'',st:'',duree:0,go:0,sec:0},r:[['c',{seg:[[0,0]],vit:1,tot:1,zero:0,net:0}]]};

/* Lecture d'un .mkv, morceau par morceau */
const MERES=new Set([0x18538067,0x1F43B675,0xA0,0x1654AE6B,0xAE,0xE1,0x6D80,0x6240,0x5034,0x1549A966]);
async function mkv(f,surPistes,surBloc,avance){
let buf=new Uint8Array(0),deb=0,pos=0;const M=4<<20;
const veut=async n=>{if(pos>=deb&&pos+n<=deb+buf.length)return;const fin=Math.min(f.size,pos+Math.max(n,M));buf=new Uint8Array(await f.slice(pos,fin).arrayBuffer());deb=pos};
const vint=garde=>{let i=pos-deb,b=buf[i],l=1,m=128;while(l<=8&&!(b&m)){m>>=1;l++}if(l>8)throw Error('mkv illisible à '+pos);let v=garde?b:b&(m-1),un=(b&(m-1))===m-1;for(let k=1;k<l;k++){v=v*256+buf[i+k];if(buf[i+k]!==255)un=false}pos+=l;return[v,un]};
const ent=(p,n)=>{let v=0;for(let i=0;i<n;i++)v=v*256+buf[p-deb+i];return v},txt=(p,n)=>new TextDecoder().decode(buf.subarray(p-deb,p-deb+n)).replace(/\0/g,'');
const flo=(p,n)=>{const d=new DataView(buf.buffer,buf.byteOffset+p-deb,n);return n===4?d.getFloat32(0):d.getFloat64(0)};
const P=[];let ech=1e6,duree=0,tc=0,dit=false,bloc=null,vu=0;
await veut(4);if(ent(0,4)!==0x1A45DFA3)throw Error('pas un fichier mkv');
while(pos<f.size-2){if(arret)throw Error('arrêt');await veut(Math.min(16,f.size-pos));const[id]=vint(true),[n,inconnu]=vint(false);
if(id===0x1F43B675){if(!dit){dit=true;await surPistes(P,duree*ech/1e9)}if(pos-vu>4e7){vu=pos;avance(pos/f.size);await new Promise(r=>setTimeout(r))}}
if(id===0xAE)P.push({});if(id===0xA0&&bloc){surBloc(bloc);bloc=null}
if(MERES.has(id))continue;if(inconnu)throw Error('taille inconnue');
const p=pos,t=P[P.length-1];
if([0x2AD7B1,0x4489,0xE7,0xD7,0x83,0x86,0x63A2,0x22B59C,0x22B59D,0x536E,0x9F,0xB5,0x4254,0x4255,0x9B].includes(id)){await veut(n);
if(id===0x2AD7B1)ech=ent(p,n);else if(id===0x4489)duree=flo(p,n);else if(id===0xE7)tc=ent(p,n);else if(id===0xD7)t.n=ent(p,n);else if(id===0x83)t.type=ent(p,n);else if(id===0x86)t.codec=txt(p,n);else if(id===0x63A2)t.prive=buf.slice(p-deb,p-deb+n);
else if(id===0x22B59C||id===0x22B59D)t.lang=txt(p,n);else if(id===0x536E)t.nom=txt(p,n);else if(id===0x9F)t.can=ent(p,n);else if(id===0xB5)t.hz=flo(p,n);else if(id===0x4254)t.comp=ent(p,n);else if(id===0x4255)t.tete=buf.slice(p-deb,p-deb+n);else if(bloc)bloc.dur=ent(p,n)*ech/1e9}
else if(id===0xA3||id===0xA1){await veut(Math.min(16,n));const[num]=vint(false),pi=P.find(x=>x.n===num);if(pi?.garde){await veut(n-(pos-p));let r=ent(pos,2);if(r>32767)r-=65536;const fl=ent(pos+2,1);pos+=3;const fin=p+n,L=[],lac=(fl>>1)&3;
if(!lac)L.push(fin-pos);else{const k=ent(pos,1);pos++;let s=0;if(lac===1)for(let i=0;i<k;i++){let v=0,b;do{b=ent(pos,1);pos++;v+=b}while(b===255);L.push(v);s+=v}
else if(lac===3){let a=vint(false)[0];L.push(a);s=a;for(let i=1;i<k;i++){const q=pos,v=vint(false)[0],l=pos-q;a+=v-(2**(7*l-1)-1);L.push(a);s+=a}}else{const v=(fin-pos)/(k+1);for(let i=0;i<k;i++){L.push(v);s+=v}}L.push(fin-pos-s)}
const D=[];for(const l of L){let d=buf.slice(pos-deb,pos-deb+l);if(pi.comp===3&&pi.tete){const c=new Uint8Array(pi.tete.length+l);c.set(pi.tete);c.set(d,pi.tete.length);d=c}D.push(d);pos+=l}
const B={pi,t:(tc+r)*ech/1e9,D};if(id===0xA1)bloc=B;else surBloc(B)}}
pos=p+n}
if(bloc)surBloc(bloc);if(!dit)throw Error('aucun son trouvé')}

/* Lecture d'un .mp4 : table des morceaux de la piste son, puis lecture dans l'ordre */
async function mp4(f,surPistes,surBloc,avance){const lis=async(p,n)=>new DataView(await f.slice(p,p+n).arrayBuffer());let p=0,moov=null;
while(p<f.size-8){const d=await lis(p,16);let n=d.getUint32(0);const t=d.getUint32(4);if(n===1)n=Number(d.getBigUint64(8));else if(!n)n=f.size-p;if(n<8)break;if(t===0x6D6F6F76){moov=await lis(p,n);break}p+=n}
if(!moov)throw Error('mp4 sans table');const u=o=>moov.getUint32(o),nom=o=>String.fromCharCode(moov.getUint8(o),moov.getUint8(o+1),moov.getUint8(o+2),moov.getUint8(o+3));
const fils=(a,z)=>{const o={};while(a<z-7){let n=u(a),e=8;if(n===1){n=Number(moov.getBigUint64(a+8));e=16}if(n<8)break;const t=nom(a+4);(o[t]??=[]).push([a+e,a+n]);a+=n}return o};
const M=fils(8,moov.byteLength);if(M.mvex)throw Error('mp4 en fragments');const P=[];let duree=0;
for(const[a,z]of M.trak||[]){const m=fils(...fils(a,z).mdia[0]),h=nom(m.hdlr[0][0]+8);if(h!=='soun')continue;const md=m.mdhd[0][0],v1=moov.getUint8(md),ech=u(md+(v1?20:12)),st=fils(...fils(...m.minf[0]).stbl[0]),e=st.stsd[0][0]+8,cod=nom(e+4);
duree=Math.max(duree,(v1?Number(moov.getBigUint64(md+24)):u(md+16))/ech);const t={type:2,n:P.length+1,ech,st,can:moov.getUint16(e+24),hz:u(e+32)/65536,codec:{'mp4a':'A_AAC','ac-3':'A_AC3','ec-3':'A_EAC3','Opus':'A_OPUS'}[cod]||cod};
if(cod==='mp4a'){const es=fils(e+36+(moov.getUint16(e+16)===1?16:0),e+u(e)).esds;if(es){let q=es[0][0]+4;const lg=()=>{let v=0,b;do{b=moov.getUint8(q++);v=v*128+(b&127)}while(b&128);return v};
q++;lg();q+=2;const g=moov.getUint8(q++);if(g&128)q+=2;if(g&64)q+=1+moov.getUint8(q);if(g&32)q+=2;q++;lg();if(moov.getUint8(q)===0x6B)t.codec='A_MPEG/L3';q+=13;if(q<es[0][1]&&moov.getUint8(q)===5){q++;const l=lg();t.prive=new Uint8Array(moov.buffer.slice(moov.byteOffset+q,moov.byteOffset+q+l))}}}P.push(t)}
await surPistes(P,duree);const t=P.find(x=>x.garde),{stsz,stts,stsc,stco,co64}=t.st,sz=stsz[0][0],fixe=u(sz+4),N=u(sz+8),taille=i=>fixe||u(sz+12+4*i),co=(stco||co64)[0][0],nc=u(co+4),adr=i=>stco?u(co+8+4*i):Number(moov.getBigUint64(co+8+8*i)),sc=stsc[0][0],ns=u(sc+4),ts=stts[0][0];
let i=0,k=0,tt=0,q=0,rq=u(ts+8),B=new Uint8Array(0),bd=0,vu=0;
for(let c=0;c<nc&&i<N;c++){while(k+1<ns&&u(sc+8+12*(k+1))<=c+1)k++;let o=adr(c),n=u(sc+12+12*k),tot=0;for(let j=0;j<n&&i+j<N;j++)tot+=taille(i+j);
if(arret)throw Error('arrêt');if(o<bd||o+tot>bd+B.length){B=new Uint8Array(await f.slice(o,o+Math.max(tot,4<<20)).arrayBuffer());bd=o}
if(o-vu>4e7){vu=o;avance(o/f.size);await new Promise(r=>setTimeout(r))}
for(;n--&&i<N;i++){const l=taille(i);surBloc({pi:t,t:tt/t.ech,D:[B.slice(o-bd,o-bd+l)]});o+=l;tt+=u(ts+12+8*q);if(!--rq&&q+1<u(ts+4)){q++;rq=u(ts+8+8*q)}}}}

/* Volume de la voix, une valeur (décibels + 100) toutes les 20 ms ; deux courbes si 6 canaux : centre, puis gauche + droite */
async function ecoute(f,avance){let dec=null,err=null,C=[],son=null,st=[],info={},pt=[];
const pose=(duree)=>{const n=Math.ceil(((duree||4000)+60)*50);C=[new Float64Array(n),new Float64Array(n)]};
const F=[[0,0,0],[0,0,0]];let tmp=new Float32Array(0),tm2=new Float32Array(0);
const sortie=a=>{try{const n=a.numberOfFrames,hz=a.sampleRate,ch=a.numberOfChannels,t0=a.timestamp/1e6;if(tmp.length<n){tmp=new Float32Array(n);tm2=new Float32Array(n)}info.can=ch;info.hz=hz;
const kh=Math.exp(-2*Math.PI*200/hz),kl=1-Math.exp(-2*Math.PI*3000/hz);
for(let v=0;v<2;v++){const o={format:'f32-planar'},X=tmp.subarray(0,n);if(ch>=6&&!v)a.copyTo(X,{...o,planeIndex:2});else{a.copyTo(X,{...o,planeIndex:0});if(ch>1){const Y=tm2.subarray(0,n);a.copyTo(Y,{...o,planeIndex:1});for(let i=0;i<n;i++)X[i]+=Y[i]}}
const S=F[v],E=C[v];for(let i=0;i<n;i++){const h=X[i]-S[0]+kh*S[1];S[0]=X[i];S[1]=h;S[2]+=kl*(h-S[2]);const j=Math.floor((t0+i/hz)*50);if(j>=0&&j<E.length)E[j]+=S[2]*S[2]}}}catch(e){err=err||e}finally{a.close()}};
const lit=new Uint8Array(await f.slice(4,8).arrayBuffer());await(String.fromCharCode(...lit)==='ftyp'?mp4:mkv)(f,async(P,duree)=>{info.duree=Math.round(duree);son=P.filter(p=>p.type===2)[0];if(!son)throw Error('aucune piste son');son.garde=true;st=P.filter(p=>p.type===17);st.forEach(p=>{if(/^S_TEXT/.test(p.codec))p.garde=true});pt=st.map(()=>[]);
info.pistes=(lit[0]===102?"mp4 ":"mkv ")+P.filter(p=>p.type===2).map(p=>`${p.codec} ${p.can||1}c`).join('+');info.st=st.map(p=>`${p.codec} ${p.lang||'eng'}${p.nom?' '+p.nom:''}`.replace(/[|;]/g,' ')).join(' ; ')||'aucun';
const cod=/AAC/.test(son.codec)?'mp4a.40.2':/OPUS/.test(son.codec)?'opus':/MPEG\/L3/.test(son.codec)?'mp3':/EAC3/.test(son.codec)?'ec-3':/AC3/.test(son.codec)?'ac-3':'';
const cfg={codec:cod,sampleRate:son.hz||48000,numberOfChannels:son.can||2,...(son.prive&&/AAC|OPUS/.test(son.codec)&&{description:son.prive})};if(!cod||!(await AudioDecoder.isConfigSupported(cfg)).supported)throw Error('son non lisible : '+son.codec);
pose(duree);dec=new AudioDecoder({output:sortie,error:e=>{err=err||e}});dec.configure(cfg)},
b=>{if(err)throw err;if(b.pi===son){const d=1024/(son.hz||48000);b.D.forEach((x,i)=>dec.decode(new EncodedAudioChunk({type:'key',timestamp:Math.round((b.t+i*d)*1e6),data:x})))}else pt[st.indexOf(b.pi)]?.push([b.t,b.t+(b.dur||2)])},
avance);
await dec.flush();if(err)throw err;dec.close();
return{info,C:C.map(E=>Uint8Array.from(E,v=>Math.max(0,Math.min(200,Math.round(100+10*Math.log10(v+1e-10))))) ),pt}}

/* Décalage des sous-titres : meilleur chemin, bloc de 20 s par bloc de 20 s, où chaque saut coûte. Cherche jusqu'à 150 s (résumé en plus ou en moins) et d'autres vitesses (copies à 25 images par seconde) */
const PAS=.05,BLOC=20,LARGE=150,VIT=[1,25/23.976,23.976/25,25/24,24/25,1.001,.999];
function voix(E){const n=Math.floor(E.length/2.5),v=new Float32Array(n);for(let i=0;i<n;i++){const a=Math.floor(i*2.5);v[i]=Math.max(E[a],E[a+1],E[a+2]||0)}
const o=new Float32Array(n),L=600;for(let d=0;d<n;d+=L){const s=v.slice(Math.max(0,d-L),d+2*L).sort(),q=x=>s[Math.floor(x*(s.length-1))],b=q(.2),h=Math.max(q(.92),b+12);for(let i=d;i<Math.min(n,d+L);i++)o[i]=Math.max(0,Math.min(1,(v[i]-b)/(h-b)))}return o}
const creneaux=(I,pas,vit=1)=>{const n=Math.ceil((I[I.length-1][1]*vit+10)/pas),o=new Float32Array(n);for(const[a,z]of I)for(let i=Math.max(0,Math.round(a*vit/pas));i<Math.min(n,Math.round(z*vit/pas));i++)o[i]=1;return o};
const gros=(V,k)=>{const o=new Float32Array(Math.floor(V.length/k));for(let i=0;i<o.length;i++){let s=0;for(let j=0;j<k;j++)s+=V[i*k+j];o[i]=s/k}return o};
function aligne(S,V,pas){const K=Math.round(LARGE/pas),N=2*K+1,lb=Math.round(BLOC/pas),nb=Math.ceil(S.length/lb),J=[];let mv=0;for(const x of V)mv+=x;mv/=V.length;
for(let b=0;b<nb;b++){const c=new Float32Array(N),fin=Math.min(S.length,(b+1)*lb);for(let i=b*lb;i<fin;i++){const p=(S[i]-.6)*pas,j0=i-K,a=Math.max(0,-j0),z=Math.min(N,V.length-j0);for(let k=a;k<z;k++)c[k]+=p*(V[j0+k]-mv)}J.push(c)}
const PRES=2.5,LOIN=25,GL=.6,W=Math.round(4/pas);let p=J[0].slice();const H=[];
for(let b=1;b<nb;b++){let m=0;for(let k=1;k<N;k++)if(p[k]>p[m])m=k;const q=new Float32Array(N),h=new Int16Array(N),f=[];let t=0;
for(let k=0,x=0;k<N;k++){while(x<N&&x<=k+W){while(f.length>t&&p[f[f.length-1]]<=p[x])f.pop();f.push(x++)}if(f[t]<k-W)t++;let v=p[k],w=k;for(const d of[-1,1])if(p[k+d]-GL>v){v=p[k+d]-GL;w=k+d}
if(p[f[t]]-PRES>v){v=p[f[t]]-PRES;w=f[t]}if(p[m]-LOIN>v){v=p[m]-LOIN;w=m}q[k]=v+J[b][k];h[k]=w}H.push(h);p=q}
let k=0;for(let i=1;i<N;i++)if(p[i]>p[k])k=i;const ch=[k],tot=p[k];for(let b=nb-2;b>=0;b--){k=H[b][k];ch.unshift(k)}
let zero=0;for(const c of J)zero+=c[K];const seg=[];ch.forEach((k,b)=>{const d=Math.round((k-K)*pas*100)/100;if(!seg.length||seg[seg.length-1][1]!==d)seg.push([b*BLOC,d])});
// Netteté : points gagnés par rapport au meilleur décalage unique situé à plus de cinq secondes
const G=new Float32Array(N);for(const c of J)for(let i=0;i<N;i++)G[i]+=c[i];let g=0;for(let i=1;i<N;i++)if(G[i]>G[g])g=i;let a2=0;for(let i=0;i<N;i++)if(Math.abs(i-g)*pas>5&&G[i]>a2)a2=G[i];
return{seg,tot:Math.round(tot),zero:Math.round(zero),net:Math.round(10*tot/(a2+1))/10}}
// Vitesse choisie sur une version grossière, puis calcul fin
function cherche(I,V){const g=gros(V,4);let vit=1,m=aligne(creneaux(I,PAS*4),g,PAS*4).tot*1.12;for(const v of VIT.slice(1)){const t=aligne(creneaux(I,PAS*4,v),g,PAS*4).tot;if(t>m){m=t;vit=v}}
const r=aligne(creneaux(I,PAS,vit),V,PAS);r.vit=Math.round(vit*1e5)/1e5;r.seg=r.seg.map(([t,d])=>[Math.round(t/vit),d]);return r}
/* Second passage : les sous-titres peuvent en plus dériver (diffusion télévisée accélérée). État = décalage et pente ; changer de pente ou sauter coûte.
   sur = repères jugés à l'oreille [temps, décalage] ; non = décalages refusés à l'oreille. */
const PENTES=Array.from({length:19},(_,i)=>(i-9)*.005);
function derive(I,V,sur=[],non=[],o={}){const pas=.05,BL=20,K=Math.round((o.large||150)/pas),N=2*K+1,S=creneaux(I,pas),lb=BL/pas,nb=Math.ceil(S.length/lb),J=[];let mv=0;for(const x of V)mv+=x;mv/=V.length;
for(let b=0;b<nb;b++){const c=new Float32Array(N),fin=Math.min(S.length,(b+1)*lb);for(let i=b*lb;i<fin;i++){const p=(S[i]-.6)*pas,j0=i-K,a=Math.max(0,-j0),z=Math.min(N,V.length-j0);for(let k=a;k<z;k++)c[k]+=p*(V[j0+k]-mv)}J.push(c)}
const bl=t=>Math.min(nb-1,Math.floor(t/BL)),mid=b=>(b+.5)*BL;
for(const[t,d]of sur){const c=J[bl(t)],k0=Math.round(d/pas)+K;for(let k=0;k<N;k++)if(Math.abs(k-k0)>12)c[k]-=60}
for(const[t,d]of non){const c=J[bl(t)],k0=Math.round(d/pas)+K;for(let k=Math.max(0,k0-20);k<=Math.min(N-1,k0+20);k++)c[k]-=30}
const P=PENTES.length,CP=o.cp??5,SAUT=o.saut??7,LOIN=o.loin??16,W=Math.round(8/pas);let p=PENTES.map(v=>J[0].map(x=>x-Math.abs(v)*20)),H=[];
for(let b=1;b<nb;b++){const M=new Float32Array(N).fill(-1e9),A=new Int8Array(N);for(let s=0;s<P;s++)for(let k=0;k<N;k++)if(p[s][k]>M[k]){M[k]=p[s][k];A[k]=s}
let m=0;for(let k=1;k<N;k++)if(M[k]>M[m])m=k;const f=[],X=new Int32Array(N);let t=0;for(let k=0,x=0;k<N;k++){while(x<N&&x<=k+W){while(f.length>t&&M[f[f.length-1]]<=M[x])f.pop();f.push(x++)}while(f[t]<k-W)t++;X[k]=f[t]}
const q=[],h=[];for(let s=0;s<P;s++){const d=Math.round(PENTES[s]*BL/pas),Q=new Float32Array(N),G=new Int32Array(N);for(let k=0;k<N;k++){const k0=k-d;let v=-1e9,w=0;
if(k0>=0&&k0<N){v=p[s][k0];w=s*N+k0;for(const e of[-1,1]){const y=k0+e;if(y>=0&&y<N&&p[s][y]-.25>v){v=p[s][y]-.25;w=s*N+y}}if(M[k0]-CP>v){v=M[k0]-CP;w=A[k0]*N+k0}const x=X[k0];
if(p[s][x]-SAUT>v){v=p[s][x]-SAUT;w=s*N+x}if(M[x]-SAUT-CP>v){v=M[x]-SAUT-CP;w=A[x]*N+x}}
if(p[s][m]-LOIN>v){v=p[s][m]-LOIN;w=s*N+m}if(M[m]-LOIN-CP>v){v=M[m]-LOIN-CP;w=A[m]*N+m}Q[k]=v+J[b][k];G[k]=w}q.push(Q);h.push(G)}H.push(h);p=q}
let s=0,k=0;for(let i=0;i<P;i++)for(let j=0;j<N;j++)if(p[i][j]>p[s][k]){s=i;k=j}const tot=p[s][k],ch=[[s,k]];for(let b=nb-2;b>=0;b--){const w=H[b][s][k];s=Math.floor(w/N);k=w%N;ch.unshift([s,k])}
return{tot:Math.round(tot),pts:ch.map(([s,k],b)=>[mid(b),Math.round((k-K)*pas*100)/100,PENTES[s]])}}
const surPts=(P,t)=>{const b=Math.max(0,Math.min(P.length-1,Math.floor(t/20)));return P[b][1]+(t-P[b][0])*P[b][2]};
const plage=(L,n)=>{const o=new Float32Array(n);for(const[a,z]of L)for(let i=Math.max(0,Math.round(a/PAS));i<Math.min(n,Math.round(z/PAS));i++)o[i]=1;return o};
const segDe=(r,t)=>{if(r.pts)return Math.floor(t/600);let d=0;r.seg.forEach(([a],i)=>{if(t>=a)d=i});return d},ou=(r,t)=>r.pts?t+surPts(r.pts,t):t*(r.vit||1)+r.seg[segDe(r,t)][1];
// Mesure retenue : sous-titres de la vidéo s'ils collent bien, sinon la voix la plus nette
function meilleur(ep){const L=R[ep]?.r;if(!L)return null;const s=L.filter(([k])=>k[0]==='s').sort((a,b)=>b[1].tot-a[1].tot)[0],v=L.filter(([k])=>k[0]!=='s').sort((a,b)=>b[1].tot-a[1].tot)[0];const d=L.find(([k])=>k==='d');if(s&&(!v||s[1].tot>1.3*v[1].tot))return s;const c=L.find(([k])=>k==='c');return d&&(d[1].rep||!c||d[1].tot>1.25*c[1].tot+10)?d:L.filter(([k])=>k!=='d'&&k[0]!=='s').sort((a,b)=>b[1].tot-a[1].tot)[0]}
// Repères tirés des réponses : sûrs (phrase entendue, avec la correction) et refusés (autre phrase)
const anciens=()=>AVANT?Object.entries(get(AVANT,{}).j||{}):[];
function reperes(ep){const L=[...anciens().map(x=>x[1]),...Object.values(J)].filter(j=>j.ep===ep);return[L.filter(j=>j.j==='J').map(j=>[j.a,j.o+(j.d[1]-j.d[0])/2]),L.filter(j=>j.j==='X').map(j=>[j.a,j.o])]}
async function calcD(ep,C){const[sur,non]=reperes(ep),r=derive((await temps())[ep],voix(C[0]),sur,non);r.rep=sur.length+non.length;return r}
async function recalcule(ep){const C=await volumes(ep);if(!C)return;const L=R[ep].r,d=['d',await calcD(ep,C)],i=L.findIndex(([k])=>k==='d');i<0?L.push(d):L[i]=d;sauve()}
// Accord entre les mesures : part des scènes que deux mesures placent à 0,3 s près
function accord(ep){const L=R[ep].r,m=meilleur(ep);const o=L.filter(x=>x!==m&&x[1].tot>40).sort((a,b)=>b[1].tot-a[1].tot)[0];if(!o)return null;const S=scenes().filter(s=>s.ep===ep);return Math.round(100*S.filter(s=>Math.abs(ou(m[1],s.a)-ou(o[1],s.a))<=.3).length/S.length)}
async function temps(){if(!T){T=await(await fetch(TEMPS)).json();for(const e in T){let p=0;const L=T[e],o=[];for(let i=0;i<L.length;i+=2){p+=L[i];o.push([p/20,(p+L[i+1])/20])}T[e]=o}}return T}
const base=()=>new Promise((ok,no)=>{const r=indexedDB.open('oreille-son3',1);r.onupgradeneeded=()=>r.result.createObjectStore('v');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
async function volumes(ep){try{const d=await base(),x=await new Promise((ok,no)=>{const q=d.transaction('v').objectStore('v').get(ep);q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)});d.close();return x}catch{return null}}
async function garde(ep,C){try{const d=await base();await new Promise((ok,no)=>{const t=d.transaction('v','readwrite');t.objectStore('v').put(C,ep);t.oncomplete=ok;t.onerror=()=>no(t.error)});d.close()}catch(e){console.warn('volume non gardé',e)}}
async function analyse(ep){const C0=AVANT&&await volumes(ep),a0=AVANT&&get(AVANT,{}).r?.[ep];if(C0&&a0?.r){etape=O.titre(ep)+' : calcul';if($('soe'))$('soe').textContent=etape;await new Promise(r=>setTimeout(r,60));const d0=Date.now(),d=['d',await calcD(ep,C0)];return{info:{...a0.info,sec:Math.round((Date.now()-d0)/1000)},r:[...a0.r,d]}}
const f=await O.fichierDe(ep);if(!f)throw Error('vidéo introuvable');const d0=Date.now(),I=(await temps())[ep],{info,C,pt}=await ecoute(f,x=>{etape=`${O.titre(ep)} : ${Math.round(x*100)} %`;const z=$('soe');if(z)z.textContent=etape});
await garde(ep,C);const r=[],souffle=()=>new Promise(r=>setTimeout(r));await souffle();r.push(['c',cherche(I,voix(C[0]))]);if((CLE!=='gw'||LISTE)){await souffle();r.push(['d',await calcD(ep,C)])}if(info.can>=6){await souffle();r.push(['g',cherche(I,voix(C[1]))])}
for(const[i,L]of pt.entries())if(L.length>50){await souffle();r.push(['s'+i,cherche(I,plage(L,Math.ceil((L[L.length-1][1]+10)/PAS)))])}
return{info:{...info,go:Math.round(f.size/1e7)/100,sec:Math.round((Date.now()-d0)/1000)},r}}
async function lance(){if(enRoute)return;enRoute=true;arret=false;try{verrou=await navigator.wakeLock?.request('screen')}catch{}
try{for(const ep of dispo()){if(arret)break;if(R[ep]?.r)continue;etape=O.titre(ep);if(actif())liste();try{R[ep]=await analyse(ep)}catch(e){if(arret)break;R[ep]={err:String(e.message||e)}}sauve()}}finally{enRoute=false;verrou?.release?.().catch(()=>{});verrou=null;if(actif())liste()}}

/* Vérification à l'oreille : deux répliques par épisode, loin l'une de l'autre, trois si l'analyse a trouvé plusieurs parties. Un écart en appelle deux de plus dans le même épisode. */
const faux=j=>j.j==='X'||j.j==='J'&&j.d[0]*j.d[1]<0&&Math.min(Math.abs(j.d[0]),Math.abs(j.d[1]))>=.5;
const jug=ep=>Object.values(J).filter(j=>j.ep===ep);
function prevu(ep){const m=meilleur(ep);if(!m)return 0;const L=jug(ep);if(NB)return Math.min(NB+4,NB+2*L.filter(faux).length+L.filter(j=>j.j==='?').length);if(m[1].pts)return Math.min(6,3+2*L.filter(faux).length);const S=m[1].seg,longs=S.filter(([t],i)=>(S[i+1]?.[0]??1e9)-t>=240).length;return Math.min(5,Math.min(3,Math.max(2,longs))+(L.some(faux)?2:0)+L.filter(j=>j.j==='?').length)}
const cand=ep=>scenes().filter(s=>s.ep===ep&&!J[s.id]&&!anciens().some(([i,j])=>i===s.id&&j.j==='J')&&!jug(ep).some(j=>Math.abs(j.a-s.a)<3)&&s.z-s.a>=1.2&&s.z-s.a<=8);
const reste=ep=>LISTE?scenes().filter(s=>s.ep===ep&&LISTE.includes(s.id)&&!J[s.id]).length:Math.min(cand(ep).length,Math.max(0,prevu(ep)-jug(ep).length));
function suivante(){for(const ep of eps()){if(!reste(ep))continue;if(LISTE)return scenes().filter(s=>s.ep===ep&&LISTE.includes(s.id)&&!J[s.id]).sort((a,b)=>a.a-b.a)[0];const L=jug(ep),C=cand(ep),r=meilleur(ep)[1],fin=Math.max(...scenes().filter(s=>s.ep===ep).map(s=>s.a)),vus=new Set(L.map(j=>segDe(r,j.a)));
const v=s=>L.length?Math.min(...L.map(j=>Math.abs(j.a-s.a)))+(vus.has(segDe(r,s.a))?0:600):-Math.abs(s.a-fin*.15);return C.sort((a,b)=>v(b)-v(a))[0]}return null}
const bornes=()=>{const s=cur.s,d=ou(meilleur(s.ep)[1],s.a)-s.a;return[s.a+d-.2-cur.d[0],s.z+d+(s.fz??0)+cur.d[1]]};
const joue=()=>cur&&O.play(cur.s,...bornes());
async function pose(s,d){cur={s,d:d||[0,0],h:'',pas:0,sens:''};t0=Date.now();O.stop();O.montre('sonde',true);dessine();const moi=cur,e=await O.ouvre(s);if(cur!==moi)return;if(e){liste();O.fail(e);return}joue()}
const fr=x=>Math.abs(x).toLocaleString('fr-FR'),dit=()=>{const[x,y]=cur.d;if(Math.abs(x+y)<.05&&Math.abs(x)>.05)return`Extrait ${x>0?'avancé':'reculé'} de ${fr(x)} s.`;const f=(v,n,a)=>Math.abs(v)<.05?'':`${n} ${v>0?'allongé':'raccourci'}${a} de ${fr(v)} s. `;return f(x,'Début','')+f(y,'Fin','e')};
function dessine(){const n=eps().reduce((a,e)=>a+reste(e),0);
box.innerHTML=`<div class="top"><button class="lnk" data-q="liste" style="margin-top:0">‹ Arrêter</button><span class="dim" style="padding-top:12px">${esc(O.titre(cur.s.ep))}, reste ${n||1}</span></div>
${cur.s.li.map(([t])=>`<p class="en" lang="en" style="margin-top:4px">${esc(t)}</p>`).join('')}<p class="dim" id="sod" role="status" style="min-height:1.5em">${dit()}</p>
<button class="go full" data-q="juste">Juste</button><div class="row two" style="margin-top:8px"><button data-q="rejoue">Réécouter</button><button data-q="autre">Ce n'est pas cette phrase</button><button data-q="2+">Extrait trop tard</button><button data-q="2-">Extrait trop tôt</button><button data-q="0+">Début coupé</button><button data-q="0-">Début trop long</button><button data-q="1+">Fin coupée</button><button data-q="1-">Fin trop longue</button></div>
<div class="row two" style="margin-top:8px"><button data-q="nsp">Je ne sais pas</button>${Object.keys(J).length?'<button data-q="avant">Réplique précédente</button>':''}</div>
<p class="dim">Chaque correction rejoue l'extrait. Touche « Juste » dès que tu entends la phrase entière, puis la suivante démarre.</p>`}
function glisse(s){const v=s==='+'?.5:-.5;cur.d=[r1(cur.d[0]+v),r1(cur.d[1]-v)];cur.h+='2'+s;cur.sens='';$('sod').textContent=dit();joue()}
function corrige(i,s){const c=i+s;cur.pas=cur.sens===c?Math.min(.4,cur.pas+.1):cur.sens===i+(s==='+'?'-':'+')?Math.max(.1,Math.floor(cur.pas*5)/10):.2;cur.sens=c;const lg=cur.s.z-cur.s.a+cur.d[1-i],x=cur.d[i]+(s==='+'?cur.pas:-cur.pas);cur.d[i]=r1(Math.max(.4-lg,Math.min(4,x)));cur.h+=c;$('sod').textContent=dit();joue()}
function note(j){const s=cur.s;J[s.id]={j,d:j==='J'?cur.d:[0,0],h:cur.h,ep:s.ep,a:s.a,z:s.z,f:s.fz??0,o:Math.round(100*(ou(meilleur(s.ep)[1],s.a)-s.a))/100,n:1+Math.max(0,...Object.values(J).map(x=>x.n)),t:Math.round((Date.now()-t0)/1000)};sauve();const ep=s.ep;if(faux(J[s.id])&&R[ep].r.some(([k])=>k==='d')){O.stop();box.innerHTML='<h2>Je recale l\'épisode…</h2><p role="status">Ta réponse sert à refaire le calcul, quelques secondes.</p>';setTimeout(()=>recalcule(ep).catch(console.warn).then(()=>{if(actif())avance()}),60);return}avance()}
const avance=()=>{const s=suivante();s?pose(s):liste()};
function avant(){const[id,j]=Object.entries(J).sort((a,b)=>b[1].n-a[1].n)[0]||[];if(!j)return;delete J[id];sauve();const s=scenes().find(x=>x.id===id);s?pose(s,[...j.d]):liste()}

/* Page */
function liste(){cur=null;O.stop();O.montre('sonde');const E=dispo(),fait=E.filter(e=>R[e]?.r),rat=E.filter(e=>R[e]?.err),abs=eps().filter(e=>!E.includes(e)),aff=E.length-fait.length-rat.length,nr=fait.reduce((a,e)=>a+reste(e),0),nj=Object.keys(J).length;
const el=!E.length?`<p>Je ne trouve pas les vidéos de ${NOM} dans tes dossiers.</p><button class="go full" data-q="dir">Ajouter leur dossier</button>`
:enRoute?`<h2>1. Le son</h2><p><b id="soe" role="status">${esc(etape)}</b></p><p class="dim">${fait.length} sur ${E.length} faits. Laisse cette page ouverte et l'écran allumé.</p><button class="full" data-q="stop">Mettre en pause</button>`
:aff||rat.length&&!fait.length?`<h2>1. Le son</h2><p>Rien à écouter : ton téléphone compare la voix et les sous-titres. ${AVANT?'Le son des épisodes '+QUE.join(' et ')+' est déjà relevé : compte quelques secondes.':'Compte environ 1 min par épisode, page ouverte et écran allumé.'}</p><button class="go full" data-q="lance">${fait.length?'Continuer':rat.length?'Réessayer':'Lancer l\'analyse'}</button>`
:CLE==='gw'&&!LISTE?`<h2>2. Le fichier</h2><p>${pl(fait.length,'épisode')} analysé${fait.length>1?'s':''}. Rien à écouter pour l'instant : enregistre le fichier du son et joins-le à la conversation avec Claude.</p><button class="go full" data-q="son">Enregistrer le fichier du son</button><div id="sos" role="status"></div>`
:nr?`<h2>${LISTE?'Vérification':'2. L\'oreille'}</h2><p>${LISTE?'Les épisodes sont recalés.':`${pl(fait.length,'épisode')} analysé${fait.length>1?'s':''}.`} Écoute ${pl(nr,'réplique')}, déjà recalée${nr>1?'s':''}, pour confirmer. Tu peux t'arrêter quand tu veux.</p><button class="go full" data-q="suite">${nj?'Continuer':'Commencer'}</button>`
:`<h2>${LISTE?'':'3. '}C'est fini</h2><p>Copie le résultat, puis colle-le dans la conversation avec Claude.</p>`;
box.innerHTML=`<button class="lnk" data-q="regl" style="margin-top:0">‹ Réglages</button><h1>Caler ${NOM}</h1>${el}`+
(!enRoute&&(CLE!=='gw'||LISTE)&&(fait.length||rat.length)?`<button class="${aff||nr?'':'go '}full" data-q="copier" style="margin-top:8px">Copier pour Claude</button><div id="soc" role="status"></div>`:'')+
(!enRoute&&rates().length?`<h2 style="margin-top:22px">Épisodes non calés</h2><p>L'analyse a échoué pour ${pl(rates().length,'épisode')} (${rates().map(num).join(', ')}). Rien à écouter : enregistre ce fichier et joins-le à la conversation avec Claude, qui cherchera la cause.</p><button class="go full" data-q="son">Enregistrer le fichier du son</button><div id="sos" role="status"></div>`:'')+
(E.length?`<div style="margin-top:22px">${eps().map(e=>{const m=meilleur(e),k=jug(e).length,ac=m&&accord(e);return`<div class="sig"><p><b>Épisode ${num(e)}</b><br><span class="dim">${abs.includes(e)?'Vidéo absente du téléphone':R[e]?.err?'Non analysé : '+esc(R[e].err):!m?'À analyser':LISTE?`${jug(e).length} sur ${jug(e).length+reste(e)}`:(()=>{const D=(m[1].pts||m[1].seg).map(x=>x[1]),a=Math.min(...D),b=Math.max(...D),t=x=>(x>0?'+':x<0?'-':'')+fr(r1(x));return(m[1].vit&&m[1].vit!==1?'Vitesse différente, recalée. ':'')+(b-a<.35?`Décalage ${t(D[0])} s`:`Décalages de ${t(a)} à ${t(b)} s`)})()+(ac!=null?`, deux mesures d'accord à ${ac} %`:'')+(k&&!LISTE?`<br>${pl(k,'réplique')} écoutée${k>1?'s':''}`:'')}</span></p></div>`}).join('')}</div>`:'')+(rat.length&&!enRoute?'<button class="lnk" data-q="lance">Réessayer les épisodes non analysés</button>':'')}
const B64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
// Volume de la voix, 0 à 3 toutes les 0,15 s, trois valeurs par caractère : seulement pour un épisode qui reste douteux
async function releveSon(ep){const C=await volumes(ep);if(!C)return'';const g=gros(voix(C[0]),3);let o='';for(let i=0;i<g.length;i+=3){let v=0;for(let j=0;j<3;j++)v=v*4+Math.min(3,Math.floor((g[i+j]||0)*4));o+=B64[v]}return o}
const seg=a=>a.pts?a.pts.filter(([t,d,p],i)=>!i||Math.abs(a.pts[i-1][1]+20*a.pts[i-1][2]-d)>.04||p!==a.pts[i-1][2]).map(x=>x.join(':')).join(' '):a.seg.map(([t,d])=>t+':'+d).join(' ');
async function texte(){const S=[];if(AVANT)for(const e of eps())if(R[e]?.r&&jug(e).slice().sort((a,b)=>b.n-a.n).slice(0,3).some(faux))S.push(`SON E${num(e)} ${await releveSon(e)}`);const f=v=>v.toFixed(2).replace(/\.?0+$/,'')||'0';return['CALAGE v2 '+G+' lot '+O.lot(),...eps().filter(e=>R[e]).map(e=>R[e].err?`E${num(e)}|échec : ${R[e].err}`:[`E${num(e)}`,R[e].info.pistes,`st ${R[e].info.st}`,`${R[e].info.duree}s ${R[e].info.go}Go ${R[e].info.sec}s`,`retenu ${meilleur(e)[0]} accord ${accord(e)??'-'}`,...R[e].r.map(([k,a])=>`${k} ${a.tot}/${a.zero??'-'} net${a.net??'-'} v${a.vit??'-'} ${seg(a)}`)].join('|')),
'scène|ép|réponse|début|fin|a|fz|décalage analysé|appuis',...Object.entries(J).sort((a,b)=>a[1].n-b[1].n).map(([id,j])=>[id,'E'+num(j.ep),j.j,f(j.d[0]),f(j.d[1]),f(j.a),f(j.f),f(j.o),j.h].join('|')),...S,'FIN'].join('\n')}
// Son des épisodes que l'analyse n'a pas su caler (deux « autre phrase » ou plus) : volume de la voix et nom du fichier, pour que Claude cherche la cause
const rates=()=>LISTE||CLE==='gw'&&!LISTE?[]:eps().filter(e=>R[e]?.r&&jug(e).filter(j=>j.j==='X').length>1);
// Fichier zip sans compression, à joindre à la conversation : volumes bruts (un octet par 20 ms) de tous les épisodes déjà analysés, et infos.json
function zip(F){const cr=d=>{let c=-1;for(const x of d){c^=x;for(let k=0;k<8;k++)c=c>>>1^(c&1?0xEDB88320:0)}return(c^-1)>>>0},L=[],D=[];let o=0;
const e=(n,f)=>{const v=new DataView(new ArrayBuffer(n));f(v);return new Uint8Array(v.buffer)};
for(const[nom,d]of F){const n=new TextEncoder().encode(nom),c=cr(d),com=(v,i)=>{v.setUint16(i,20,true);v.setUint16(i+8,0x5D9E,true);v.setUint32(i+10,c,true);v.setUint32(i+14,d.length,true);v.setUint32(i+18,d.length,true);v.setUint16(i+22,n.length,true)};
L.push(e(30,v=>{v.setUint32(0,0x04034B50,true);com(v,4)}),n,d);D.push(e(46,v=>{v.setUint32(0,0x02014B50,true);v.setUint16(4,20,true);com(v,6);v.setUint32(42,o,true)}),n);o+=30+n.length+d.length}
const t=D.reduce((a,x)=>a+x.length,0);return new Blob([...L,...D,e(22,v=>{v.setUint32(0,0x06054B50,true);v.setUint16(8,F.length,true);v.setUint16(10,F.length,true);v.setUint32(12,t,true);v.setUint32(16,o,true)})],{type:'application/zip'})}
async function fichierSon(){const z=$('sos');z.innerHTML='<p>Je prépare le fichier, quelques secondes.</p>';try{const F=[],N={};for(const e of Object.keys(await temps())){const C=await volumes(e);if(!C)continue;try{N[e]=(await O.fichierDe(e))?.name||''}catch{}F.push([e+'.u8',C[0]]);if(R[e]?.info?.can>=6&&C[1])F.push([e+'-g.u8',C[1]]);await new Promise(r=>setTimeout(r))}
if(!F.length)throw Error('le son analysé n\'est plus sur ce téléphone');F.push(['infos.json',new TextEncoder().encode(JSON.stringify({serie:G,lot:O.lot(),noms:N,r:R,j:J}))]);
const u=URL.createObjectURL(zip(F)),a=document.createElement('a');a.href=u;a.download=G+'-son.zip';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),6e4);
z.innerHTML=`<p><b>${G}-son.zip est dans tes téléchargements</b> (${pl(F.filter(f=>/\d\.u8$/.test(f[0])).length,'épisode')}). Joins-le à la conversation avec Claude, avec le bouton +.</p>`}catch(e){z.innerHTML='<p>Échec : '+esc(String(e.message||e))+'</p>'}}
async function copier(){const c=await texte(),z=$('soc');try{await navigator.clipboard.writeText(c);z.innerHTML='<p><b>Copié.</b> Dans la conversation avec Claude, appuie longuement dans la zone de message, touche « Coller », puis envoie.</p>'}catch{z.innerHTML='<p>Copie ce texte et colle-le dans la conversation :</p><textarea rows="5" readonly></textarea>';z.lastChild.value=c;z.lastChild.select()}}
box.addEventListener('click',e=>{if(!actif())return;const q=e.target.closest('[data-q]')?.dataset.q;if(!q)return;if(q==='regl')O.regl();else if(q==='dir')O.dir();else if(q==='lance'){for(const e in R)if(R[e].err)delete R[e];lance()}else if(q==='stop'){arret=true;$('soe').textContent='Pause…'}else if(q==='copier')copier();else if(q==='son')fichierSon();else if(q==='suite')avance();else if(q==='liste')liste();
else if(!cur)return;else if(q==='juste')note('J');else if(q==='nsp')note('?');else if(q==='autre')note('X');else if(q==='rejoue')joue();else if(q==='avant')avant();else if(q[0]==='2')glisse(q[1]);else corrige(+q[0],q[1])});
return{liste,joue,enCours:()=>!!cur,quitte(){cur=null}}});
