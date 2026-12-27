/* Affinage du calage de The Good Wife : module TEMPORAIRE. Rien à écouter.
   Reprend le volume de la voix gardé sur le téléphone (IndexedDB « oreille-son » ; à défaut, relit la vidéo), essaie plusieurs réglages de la recherche de décalage,
   garde celui qui colle le mieux aux répliques jugées à l'oreille (PTS : temps du texte, décalage), puis refait la recherche en tenant compte de ces répliques.
   Ne change aucun réglage : donne un texte à copier. temps-gw.json : temps des sous-titres, sans aucun texte.
   Pour retirer le module : supprimer sondage.js et temps-gw.json et, dans index.html, tout ce qui porte le mot « sonde » (repéré par SONDAGE). */
window.SONDE=(O=>{
const{$,esc,get,put,pl}=O,box=$('sonde'),G='the-good-wife';
const PTS={"the-good-wife-s1e18":[[148,0.7],[1640,0.88]],"the-good-wife-s1e4":[[1584,1.52],[672,0.54],[870,0.01]],"the-good-wife-s1e19":[[2252,0.59],[535,0.5],[1543,-0.3]],"the-good-wife-s1e22":[[2057,-0.3],[974,-1.35],[707,0.0],[1068,-0.45]],"the-good-wife-s1e1":[[2520,0.18]],"the-good-wife-s1e6":[[829,-1.31],[2218,0.5],[1640,-1.54],[192,-1.34],[91,0.1],[1080,-1.4],[1955,0.55],[2012,-0.4],[2259,0.0]],"the-good-wife-s1e7":[[1772,-1.11],[909,-0.81]],"the-good-wife-s1e8":[[1672,-1.0],[2554,-1.05],[226,-1.39],[60,-1.4],[1056,0.18],[2484,-1.1]],"the-good-wife-s1e21":[[2158,-0.19],[387,-0.1]],"the-good-wife-s1e2":[[183,-0.3],[1407,-0.9],[2190,-1.1]],"the-good-wife-s1e3":[[1285,0.45]],"the-good-wife-s1e5":[[1241,0.0]],"the-good-wife-s1e9":[[111,-0.63],[1189,-0.68],[2532,-1.38]],"the-good-wife-s1e10":[[1328,-0.2]],"the-good-wife-s1e11":[[1520,-0.5]],"the-good-wife-s1e12":[[1242,0.45]],"the-good-wife-s1e13":[[118,0.65],[1338,-1.15],[2468,-0.3]],"the-good-wife-s1e14":[[1302,-0.45]],"the-good-wife-s1e15":[[111,-0.85],[1304,-1.1],[2417,1.0]],"the-good-wife-s1e16":[[1232,-0.35]],"the-good-wife-s1e17":[[1207,0.25]],"the-good-wife-s1e20":[[157,-0.25],[1396,-1.5],[2410,0.45]],"the-good-wife-s1e23":[[123,-0.45],[1192,-1.3],[2480,-0.25]]};
let res=null,T=null,enRoute=false,arret=false,etape='',verrou=null;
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
const PAS=.05,MAX=2.5,BLOC=10,K=MAX/PAS,N=2*K+1,NB=BLOC/PAS;
function norme(v,bas,haut,mini){const n=v.length,o=new Float32Array(n),L=600;for(let d=0;d<n;d+=L){const s=v.slice(Math.max(0,d-L),d+2*L).sort(),q=x=>s[Math.floor(x*(s.length-1))],b=q(bas),h=Math.max(q(haut),b+mini);for(let i=d;i<Math.min(n,d+L);i++)o[i]=Math.max(0,Math.min(1,(v[i]-b)/(h-b)))}return o}
const pas20=E=>{const n=Math.floor(E.length/2.5),v=new Float32Array(n);for(let i=0;i<n;i++){const a=Math.floor(i*2.5);v[i]=Math.max(E[a],E[a+1],E[a+2]||0)}return v};
// Trois façons d'entendre la voix : volume du centre ; centre comparé aux côtés ; les deux
function voix(C){const c=pas20(C[0]),g=pas20(C[1]),a=norme(c,.2,.92,12),d=norme(c.map((x,i)=>x-g[i]),.2,.92,8);return[a,d,a.map((x,i)=>Math.sqrt(x*d[i]))]}
const creneaux=(I,n)=>{const o=new Float32Array(n);for(const[a,z]of I)for(let i=Math.max(0,Math.round(a/PAS));i<Math.min(n,Math.round(z/PAS));i++)o[i]=1;return o};
function gains(S,V){const nb=Math.ceil(S.length/NB),J=[];let mv=0;for(const x of V)mv+=x;mv/=V.length;
for(let b=0;b<nb;b++){const c=new Float32Array(N),f=Math.min(S.length,(b+1)*NB);for(let k=0;k<N;k++){let s=0;for(let i=b*NB;i<f;i++){const j=i+k-K;if(j>=0&&j<V.length)s+=(S[i]-.6)*(V[j]-mv)}c[k]=s*PAS}J.push(c)}return J}
// bonus : répliques jugées, avec leur poids
function chemin(J,SAUT,bonus=[],poids=0){const nb=J.length,G=.3*SAUT,X=J.map(c=>c.slice());for(const[t,d]of bonus){const b=Math.min(nb-1,Math.floor(t/BLOC));for(let k=0;k<N;k++)X[b][k]-=poids*Math.min(.8,Math.max(0,Math.abs((k-K)*PAS-d)-.15))}
let p=X[0].slice();const H=[];for(let b=1;b<nb;b++){let m=0;for(let k=1;k<N;k++)if(p[k]>p[m])m=k;const q=new Float32Array(N),h=new Int16Array(N);for(let k=0;k<N;k++){let v=p[k],w=k;for(const d of[-1,1])if(p[k+d]-G>v){v=p[k+d]-G;w=k+d}if(p[m]-SAUT>v){v=p[m]-SAUT;w=m}q[k]=v+X[b][k];h[k]=w}H.push(h);p=q}
let k=0;for(let i=1;i<N;i++)if(p[i]>p[k])k=i;const ch=[k];for(let b=nb-2;b>=0;b--){k=H[b][k];ch.unshift(k)}return ch.map(k=>(k-K)*PAS)}
const lu=(ch,t)=>ch[Math.min(ch.length-1,Math.floor(t/BLOC))];
async function temps(){if(!T){T=await(await fetch('temps-gw.json?v=1')).json();for(const e in T){let p=0;const L=T[e],o=[];for(let i=0;i<L.length;i+=2){p+=L[i];o.push([p/20,(p+L[i+1])/20])}T[e]=o}}return T}
const base=()=>new Promise((ok,no)=>{const r=indexedDB.open('oreille-son',1);r.onupgradeneeded=()=>r.result.createObjectStore('v');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
async function volume(ep){let d;try{d=await base();const C=await new Promise((ok,no)=>{const q=d.transaction('v').objectStore('v').get(ep);q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)});if(C)return C}catch(e){console.warn(e)}finally{d?.close()}
const f=await O.fichierDe(ep);if(!f)throw Error('vidéo introuvable');relus++;const{C}=await ecoute(f,x=>montreEtape(`${O.titre(ep)}, relecture : ${Math.round(x*100)} %`));
try{d=await base();await new Promise((ok,no)=>{const t=d.transaction('v','readwrite');t.objectStore('v').put(C,ep);t.oncomplete=ok;t.onerror=()=>no(t.error)});d.close()}catch(e){console.warn('volume non gardé',e)}return C}
let relus=0;const montreEtape=x=>{etape=x;const z=$('soe');if(z)z.textContent=x},souffle=()=>new Promise(r=>setTimeout(r,20));
const SAUTS=[.7,1,1.5,2,2.5,3.5,5];
async function lance(){if(enRoute)return;enRoute=true;arret=false;relus=0;const t0=Date.now(),JJ={},echecs=[];try{verrou=await navigator.wakeLock?.request('screen')}catch{}
try{liste();const TT=await temps();for(const ep of eps()){if(arret)return;montreEtape(O.titre(ep));await souffle();try{const C=await volume(ep),I=TT[ep],S=creneaux(I,Math.ceil((I[I.length-1][1]+10)/PAS));JJ[ep]=[];for(const V of voix(C)){JJ[ep].push(gains(S,V));await souffle()}}catch(e){if(arret)return;echecs.push(num(ep)+' : '+(e.message||e))}}
const E=Object.keys(JJ),tous=[];if(!E.length)throw Error(echecs.join(' ; ')||'aucun épisode');montreEtape('Choix du meilleur réglage…');await souffle();
// écart avec les répliques jugées, pour chaque réglage
for(let v=0;v<3;v++)for(const s of SAUTS){const x={v,s,e:{}};let D=[];for(const ep of E){const c=chemin(JJ[ep][v],s);x.e[ep]=(PTS[ep]||[]).map(([t,d])=>d-lu(c,t));D.push(...x.e[ep])}D.sort((a,b)=>a-b);x.b=D[D.length>>1]||0;tous.push(x);await souffle()}
const cout=(x,L,b)=>{let s=0,n=0;for(const ep of L)for(const d of x.e[ep]){s+=Math.min(1,Math.abs(d-b));n++}return n?s/n:0},med=(x,L)=>{const D=L.flatMap(ep=>x.e[ep]).sort((a,b)=>a-b);return D[D.length>>1]||0};
const mieux=L=>tous.reduce((a,x)=>{const c=cout(x,L,med(x,L));return!a||c<a.c?{x,c,b:med(x,L)}:a},null),M=mieux(E);
// même choix en laissant chaque épisode de côté : mesure honnête
let H=[];for(const ep of E){const A=E.filter(e=>e!==ep);if(!A.length||!PTS[ep])continue;const m=mieux(A);H.push(...m.x.e[ep].map(d=>Math.abs(d-m.b)))}
const f2=x=>(+x).toFixed(2),L=['AFFINAGE v1 lot '+O.lot(),`meilleur v${M.x.v} s${M.x.s} biais ${f2(M.b)} écart ${f2(M.c)}`,`mis de côté : ${H.length} points, moyenne ${f2(H.reduce((a,b)=>a+b,0)/(H.length||1))}, plus de 0,6 : ${H.filter(x=>x>.6).length}`,'essais '+tous.map(x=>`${x.v}/${x.s}:${f2(cout(x,E,x.b))}`).join(' ')];
for(const ep of E){const c=chemin(JJ[ep][M.x.v],M.x.s,(PTS[ep]||[]).map(([t,d])=>[t,d-M.b]),M.x.s*2.5).map(x=>x+M.b),sg=[];let i=0;while(i<c.length){let j=i;while(j+1<c.length&&Math.abs(c[j+1]-c[i])<.16)j++;const q=c.slice(i,j+1).sort((a,b)=>a-b);sg.push(i*BLOC+':'+(+q[q.length>>1].toFixed(2)));i=j+1}L.push(`E${num(ep)} ${sg.join(' ')}`)}
if(echecs.length)L.push('échecs '+echecs.join(' ; '));L.push(`relus ${relus}, ${Math.round((Date.now()-t0)/1000)} s`,'FIN');res=L.join('\n');put('affinage',res)}
catch(e){res=['AFFINAGE v1 lot '+O.lot(),'échec : '+(e.message||e),'FIN'].join('\n');put('affinage',res)}finally{enRoute=false;verrou?.release?.().catch(()=>{});verrou=null;if(!$('sonde').hidden)liste()}}

/* Page */
function liste(){res??=get('affinage',null);O.montre('sonde');
box.innerHTML=`<button class="lnk" data-q="regl" style="margin-top:0">‹ Réglages</button><h1>Affiner The Good Wife</h1>`+
(enRoute?`<p>Rien à écouter. Laisse cette page ouverte.</p><p><b id="soe" role="status">${esc(etape)}</b></p><button class="full" data-q="stop">Arrêter</button>`
:res?`<p><b>C'est fini.</b> Copie le résultat, puis colle-le dans la conversation avec Claude.</p><button class="go full" data-q="copier">Copier pour Claude</button><div id="soc" role="status"></div><button class="lnk" data-q="lance">Recommencer</button>`
:`<p>Rien à écouter : ton téléphone reprend le son déjà analysé et cherche plus finement.</p><button class="go full" data-q="lance">Lancer l'affinage</button><p class="dim">Laisse la page ouverte jusqu'à la fin.</p>`)}
const texte=()=>res;
async function copier(){const c=texte(),z=$('soc');try{await navigator.clipboard.writeText(c);z.innerHTML='<p><b>Copié.</b> Dans la conversation avec Claude, appuie longuement dans la zone de message, touche « Coller », puis envoie.</p>'}catch{z.innerHTML='<p>Copie ce texte et colle-le dans la conversation :</p><textarea rows="5" readonly></textarea>';z.lastChild.value=c;z.lastChild.select()}}
box.addEventListener('click',e=>{const q=e.target.closest('[data-q]')?.dataset.q;if(q==='regl')O.regl();else if(q==='lance'){res=null;lance()}else if(q==='stop'){arret=true;montreEtape('Arrêt…')}else if(q==='copier')copier()});
return{liste,joue(){},enCours:()=>false,quitte(){}}});
