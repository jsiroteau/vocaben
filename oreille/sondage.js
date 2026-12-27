/* Analyse du son : module TEMPORAIRE (remplace le sondage à l'oreille, voir l'historique de ce fichier). Rien à écouter.
   Pour chaque épisode de The Good Wife : lit la vidéo .mkv sur le téléphone, décode la piste son (canal central si elle en a 6), en garde le volume de la voix,
   puis cherche de combien décaler les sous-titres, partie par partie, pour que la voix tombe dessus. Ne change aucun réglage : donne un texte à copier.
   Clés : or_analyse (résultats), base IndexedDB « oreille-son » (volumes, pour ne pas tout relire). temps-gw.json : temps des sous-titres, sans aucun texte.
   Pour retirer le module : supprimer sondage.js et temps-gw.json et, dans index.html, tout ce qui porte le mot « sonde » (repéré par SONDAGE). */
window.SONDE=(O=>{
const{$,esc,get,put,pl}=O,box=$('sonde'),G='the-good-wife';
let R=get('analyse',{}),T=null,enRoute=false,arret=false,etape='',verrou=null;
const eps=()=>[...new Set(O.W().flatMap(w=>w.sc.map(s=>s.ep)))].filter(e=>e.startsWith(G)).sort((a,b)=>num(a)-num(b)),num=e=>+e.split('e').pop();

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

/* Volume de la voix, une valeur (décibels + 100) toutes les 20 ms ; deux courbes si 6 canaux : centre, puis gauche + droite */
async function ecoute(f,avance){let dec=null,err=null,C=[],son=null,st=[],info={},pt=[];
const pose=(duree)=>{const n=Math.ceil(((duree||4000)+60)*50);C=[new Float64Array(n),new Float64Array(n)]};
const F=[[0,0,0],[0,0,0]];let tmp=new Float32Array(0),tm2=new Float32Array(0);
const sortie=a=>{try{const n=a.numberOfFrames,hz=a.sampleRate,ch=a.numberOfChannels,t0=a.timestamp/1e6;if(tmp.length<n){tmp=new Float32Array(n);tm2=new Float32Array(n)}info.can=ch;info.hz=hz;
const kh=Math.exp(-2*Math.PI*200/hz),kl=1-Math.exp(-2*Math.PI*3000/hz);
for(let v=0;v<2;v++){const o={format:'f32-planar'},X=tmp.subarray(0,n);if(ch>=6&&!v)a.copyTo(X,{...o,planeIndex:2});else{a.copyTo(X,{...o,planeIndex:0});if(ch>1){const Y=tm2.subarray(0,n);a.copyTo(Y,{...o,planeIndex:1});for(let i=0;i<n;i++)X[i]+=Y[i]}}
const S=F[v],E=C[v];for(let i=0;i<n;i++){const h=X[i]-S[0]+kh*S[1];S[0]=X[i];S[1]=h;S[2]+=kl*(h-S[2]);const j=Math.floor((t0+i/hz)*50);if(j>=0&&j<E.length)E[j]+=S[2]*S[2]}}}catch(e){err=err||e}finally{a.close()}};
await mkv(f,async(P,duree)=>{info.duree=Math.round(duree);son=P.filter(p=>p.type===2)[0];if(!son)throw Error('aucune piste son');son.garde=true;st=P.filter(p=>p.type===17);st.forEach(p=>{if(/^S_TEXT/.test(p.codec))p.garde=true});pt=st.map(()=>[]);
info.pistes=P.filter(p=>p.type===2).map(p=>`${p.codec} ${p.can||1}c`).join('+');info.st=st.map(p=>`${p.codec} ${p.lang||'eng'}${p.nom?' '+p.nom:''}`.replace(/[|;]/g,' ')).join(' ; ')||'aucun';
const cod=/AAC/.test(son.codec)?'mp4a.40.2':/OPUS/.test(son.codec)?'opus':/MPEG\/L3/.test(son.codec)?'mp3':/EAC3/.test(son.codec)?'ec-3':/AC3/.test(son.codec)?'ac-3':'';
const cfg={codec:cod,sampleRate:son.hz||48000,numberOfChannels:son.can||2,...(son.prive&&/AAC|OPUS/.test(son.codec)&&{description:son.prive})};if(!cod||!(await AudioDecoder.isConfigSupported(cfg)).supported)throw Error('son non lisible : '+son.codec);
pose(duree);dec=new AudioDecoder({output:sortie,error:e=>{err=err||e}});dec.configure(cfg)},
b=>{if(err)throw err;if(b.pi===son){const d=1024/(son.hz||48000);b.D.forEach((x,i)=>dec.decode(new EncodedAudioChunk({type:'key',timestamp:Math.round((b.t+i*d)*1e6),data:x})))}else pt[st.indexOf(b.pi)]?.push([b.t,b.t+(b.dur||2)])},
avance);
await dec.flush();if(err)throw err;dec.close();
return{info,C:C.map(E=>Uint8Array.from(E,v=>Math.max(0,Math.min(200,Math.round(100+10*Math.log10(v+1e-10))))) ),pt}}

/* Décalage des sous-titres, partie par partie : meilleur chemin, où chaque saut coûte */
const PAS=.05,MAX=4,BLOC=20;
function voix(E){const n=Math.floor(E.length/2.5),v=new Float32Array(n);for(let i=0;i<n;i++){const a=Math.floor(i*2.5);v[i]=Math.max(E[a],E[a+1],E[a+2]||0)}
const o=new Float32Array(n),L=600;for(let d=0;d<n;d+=L){const s=v.slice(Math.max(0,d-L),d+2*L).sort(),q=x=>s[Math.floor(x*(s.length-1))],b=q(.2),h=Math.max(q(.92),b+12);for(let i=d;i<Math.min(n,d+L);i++)o[i]=Math.max(0,Math.min(1,(v[i]-b)/(h-b)))}return o}
const creneaux=(I,n)=>{const o=new Float32Array(n);for(const[a,z]of I)for(let i=Math.max(0,Math.round(a/PAS));i<Math.min(n,Math.round(z/PAS));i++)o[i]=1;return o};
function aligne(S,V){const K=MAX/PAS,N=2*K+1,nb=Math.ceil(S.length/(BLOC/PAS)),J=[];let mv=0;for(const x of V)mv+=x;mv/=V.length;
for(let b=0;b<nb;b++){const c=new Float32Array(N);for(let k=0;k<N;k++){let s=0;for(let i=b*BLOC/PAS;i<Math.min(S.length,(b+1)*BLOC/PAS);i++){const j=i+k-K;if(j>=0&&j<V.length)s+=(S[i]-.6)*(V[j]-mv)}c[k]=s*PAS}J.push(c)}
const SAUT=2.5,GL=.6;let p=J[0].slice(),H=[];for(let b=1;b<nb;b++){let m=0;for(let k=1;k<N;k++)if(p[k]>p[m])m=k;const q=new Float32Array(N),h=new Int16Array(N);for(let k=0;k<N;k++){let v=p[k],w=k;for(const d of[-1,1])if(p[k+d]-GL>v){v=p[k+d]-GL;w=k+d}if(p[m]-SAUT>v){v=p[m]-SAUT;w=m}q[k]=v+J[b][k];h[k]=w}H.push(h);p=q}
let k=0;for(let i=1;i<N;i++)if(p[i]>p[k])k=i;const ch=[k],tot=p[k];for(let b=nb-2;b>=0;b--){k=H[b][k];ch.unshift(k)}
let zero=0;for(const c of J)zero+=c[K];const seg=[];ch.forEach((k,b)=>{const d=Math.round((k-K)*PAS*100)/100;if(!seg.length||seg[seg.length-1][1]!==d)seg.push([b*BLOC,d])});return{seg,gain:Math.round(tot-zero),tot:Math.round(tot)}}
async function temps(){if(!T){T=await(await fetch('temps-gw.json?v=1')).json();for(const e in T){let p=0;const L=T[e],o=[];for(let i=0;i<L.length;i+=2){p+=L[i];o.push([p/20,(p+L[i+1])/20])}T[e]=o}}return T}
async function garde(ep,C){try{const d=await new Promise((ok,no)=>{const r=indexedDB.open('oreille-son',1);r.onupgradeneeded=()=>r.result.createObjectStore('v');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});await new Promise((ok,no)=>{const t=d.transaction('v','readwrite');t.objectStore('v').put(C,ep);t.oncomplete=ok;t.onerror=()=>no(t.error)});d.close()}catch(e){console.warn('volume non gardé',e)}}
async function analyse(ep){const f=await O.fichierDe(ep);if(!f)throw Error('vidéo introuvable');const t0=Date.now(),{info,C,pt}=await ecoute(f,x=>{etape=`${O.titre(ep)} : ${Math.round(x*100)} %`;const z=$('soe');if(z)z.textContent=etape});
await garde(ep,C);const I=(await temps())[ep],n=Math.ceil((I[I.length-1][1]+10)/PAS),S=creneaux(I,n),r=[['c',aligne(S,voix(C[0]))]];if(info.can>=6)r.push(['g',aligne(S,voix(C[1]))]);
pt.forEach((L,i)=>{if(L.length>50)r.push(['s'+i,aligne(S,creneaux(L,n+200))])});
return{info:{...info,go:Math.round(f.size/1e7)/100,sec:Math.round((Date.now()-t0)/1000)},r}}
async function lance(){if(enRoute)return;enRoute=true;arret=false;try{verrou=await navigator.wakeLock?.request('screen')}catch{}
try{for(const ep of eps()){if(arret)break;if(R[ep]?.r||!O.has({id:'',ep}))continue;etape=O.titre(ep);if(!$('sonde').hidden)liste();try{R[ep]=await analyse(ep)}catch(e){if(arret)break;R[ep]={err:String(e.message||e)}}put('analyse',R)}}finally{enRoute=false;verrou?.release?.().catch(()=>{});verrou=null;if(!$('sonde').hidden)liste()}}

/* Page */
function liste(){O.montre('sonde');const E=eps(),fait=E.filter(e=>R[e]?.r).length,rat=E.filter(e=>R[e]?.err),abs=E.filter(e=>!O.has({id:'',ep:e})),reste=E.length-fait-abs.length;
box.innerHTML=`<button class="lnk" data-q="regl" style="margin-top:0">‹ Réglages</button><h1>Recaler The Good Wife</h1><p>Rien à écouter : ton téléphone analyse le son des épisodes et cherche où les sous-titres sont décalés.</p>`+
(enRoute?`<p><b id="soe" role="status">${esc(etape)}</b></p><p class="dim">${fait} sur ${E.length-abs.length} faits. Laisse cette page ouverte et l'écran allumé, téléphone branché de préférence.</p><button class="full" data-q="stop">Mettre en pause</button>`
:reste?`<button class="go full" data-q="lance">${fait?'Continuer':rat.length?'Réessayer':'Lancer l\'analyse'}</button><p class="dim">${fait?`${fait} sur ${E.length-abs.length} faits. `:''}Garde cette page ouverte et l'écran allumé, téléphone branché de préférence. Tu peux mettre en pause : les épisodes terminés sont gardés.</p>`:`<p><b>C'est fini.</b> Copie le résultat, puis colle-le dans la conversation avec Claude.</p>`)+
(fait||rat.length?`<button class="${reste||enRoute?'':'go '}full" data-q="copier">Copier pour Claude</button><div id="soc" role="status"></div>`:'')+
(rat.length?`<p class="dim">Épisodes non analysés : ${rat.map(e=>num(e)).join(', ')}. ${fait?'Copie quand même le résultat.':'Copie le résultat pour que Claude voie pourquoi.'}</p>`:'')+(abs.length?`<p class="dim">Vidéos absentes du téléphone : ${abs.map(e=>num(e)).join(', ')}</p>`:'')}
const seg=a=>a.seg.map(([t,d])=>t+':'+d).join(' ');
const texte=()=>['ANALYSE v1 lot '+O.lot(),...eps().filter(e=>R[e]).map(e=>R[e].err?`E${num(e)}|échec : ${R[e].err}`:[`E${num(e)}`,`${R[e].info.pistes}`,`st ${R[e].info.st}`,`${R[e].info.duree}s ${R[e].info.go}Go ${R[e].info.sec}s`,...R[e].r.map(([k,a])=>`${k} ${a.tot}/${a.gain} ${seg(a)}`)].join('|')),'FIN'].join('\n');
async function copier(){const c=texte(),z=$('soc');try{await navigator.clipboard.writeText(c);z.innerHTML='<p><b>Copié.</b> Dans la conversation avec Claude, appuie longuement dans la zone de message, touche « Coller », puis envoie.</p>'}catch{z.innerHTML='<p>Copie ce texte et colle-le dans la conversation :</p><textarea rows="5" readonly></textarea>';z.lastChild.value=c;z.lastChild.select()}}
box.addEventListener('click',e=>{const q=e.target.closest('[data-q]')?.dataset.q;if(q==='regl')O.regl();else if(q==='lance'){for(const e in R)if(R[e].err)delete R[e];lance()}else if(q==='stop'){arret=true;etape='Pause…';$('soe').textContent=etape}else if(q==='copier')copier()});
return{liste,joue(){},enCours:()=>false,quitte(){}}});
