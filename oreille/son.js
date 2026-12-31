/* Relevé des voix : module TEMPORAIRE, chargé depuis Réglages. Copie sur le téléphone le son des répliques (5 s de marge), en Opus mono,
   dans un fichier que Jennifer joint à la conversation ; Claude y situe chaque phrase avec tools/parole.py. Rien n'est envoyé tout seul, aucune scène n'est modifiée ici.
   Fichier : zip sans compression ; un <épisode>.opus par épisode (paquets Opus de 20 ms à la suite) et infos.json
   ({ép: {nom, taille, duree, pistes, w: [[début en s, [taille de chaque paquet]]…]}}). Relevés gardés dans la base IndexedDB « oreille-voix ».
   Pour le retirer : supprimer son.js et ce qui porte le mot VOIX dans index.html. */
window.VOIX=O=>{const{$,esc,pl}=O,box=$('son'),MARGE=5,DEBIT=12000,LOT=20e6;let arret=false,enRoute=false,etape='',verrou=null,FAITS={},choixS='essai',motif={};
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


const base=()=>new Promise((ok,no)=>{const r=indexedDB.open('oreille-voix',1);r.onupgradeneeded=()=>r.result.createObjectStore('v');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
const tx=async(mode,f)=>{const d=await base();try{return await new Promise((ok,no)=>{const t=d.transaction('v',mode),q=f(t.objectStore('v'));t.oncomplete=()=>ok(q.result);t.onerror=t.onabort=()=>no(t.error)})}finally{d.close()}};
// Passages à garder : les scènes de l'épisode, avec leur marge, réunies quand elles se touchent
function fenetres(ep){const L=O.W().flatMap(m=>m.sc).filter(s=>s.ep===ep).map(s=>[Math.max(0,s.s-MARGE),s.e+MARGE]).sort((a,b)=>a[0]-b[0]),F=[];for(const[a,z]of L){const f=F[F.length-1];if(f&&a<=f[1]+1)f[1]=Math.max(f[1],z);else F.push([a,z])}return F}
/* Un passage : le son décodé arrive par morceaux, il est ramené à 16 kHz (filtre à fenêtre de Hann) puis encodé */
function passage(t0,t1){const P=[],HZ=16000,N=Math.round((t1-t0)*HZ);let buf=new Float32Array(0),bt=null,hz=0,k=0,err=null,plein=new Float32Array(4000),np=0,envoye=0;
const enc=new AudioEncoder({output:c=>{const d=new Uint8Array(c.byteLength);c.copyTo(d);P.push(d)},error:e=>{err=e}});enc.configure({codec:'opus',sampleRate:HZ,numberOfChannels:1,bitrate:DEBIT,opus:{application:'voip',frameDuration:20000}});
const vide=()=>{if(!np)return;const a=new AudioData({format:'f32',sampleRate:HZ,numberOfFrames:np,numberOfChannels:1,timestamp:Math.round(envoye/HZ*1e6),data:plein.slice(0,np)});enc.encode(a);a.close();envoye+=np;np=0};
const sort=x=>{plein[np++]=x;if(np===plein.length)vide()};
const G=12;let H=null,pas=1;const noyau=()=>{pas=hz/HZ;H=[];for(let f=0;f<32;f++){const h=[];let s=0;const L=Math.ceil(G*pas);for(let i=-L;i<=L;i++){const x=(i-f/32)/pas,w=Math.abs(x)<G?.5+.5*Math.cos(Math.PI*x/G):0,v=w*(Math.abs(x)<1e-9?1:Math.sin(Math.PI*x*.94)/(Math.PI*x*.94));h.push(v);s+=v}H.push(h.map(v=>v/s))}H.L=Math.ceil(G*pas)};
return{t0,t1,prend(X,t,h){if(err)throw err;if(!hz){hz=h;noyau()}if(bt===null)bt=t;let trou=Math.round((t-(bt+buf.length/hz))*hz);if(Math.abs(trou)<hz*.02||trou<0)trou=0;const n=new Float32Array(buf.length+trou+X.length);n.set(buf);n.set(X,buf.length+trou);buf=n;
for(;k<N;k++){const p=(t0+k/HZ-bt)*hz,i=Math.floor(p),f=Math.round((p-i)*32),j=f===32?i+1:i,h=H[f===32?0:f];if(j+H.L>=buf.length)break;let s=0;if(j-H.L>=0)for(let q=0;q<h.length;q++)s+=buf[j-H.L+q]*h[q];sort(s)}
const jeter=Math.min(buf.length,Math.floor((t0+k/HZ-bt)*hz)-H.L-4);if(jeter>hz){buf=buf.slice(jeter);bt+=jeter/hz}},
async fin(){while(k<N){sort(0);k++}vide();await enc.flush();enc.close();if(err)throw err;return[+t0.toFixed(3),P]}}}
async function releve(ep){const f=await O.fichierDe(ep);if(!f)throw Error('vidéo introuvable');const F=fenetres(ep),info={nom:f.name,taille:f.size},R=[];let err=null,son=null,cfg=null,i=0,actifs=[],fins=[];
const avance=x=>{etape=`${O.titre(ep)} : ${Math.round(x*100)} %`;const z=$('voe');if(z)z.textContent=etape};
// Un décodeur par passage : Chrome compte les temps en continu depuis le premier paquet reçu, sans voir les sauts
const ouvreP=f=>{const w={f,p:passage(...f),tmp:new Float32Array(0)};w.dec=new AudioDecoder({error:e=>{err??=e},output:a=>{try{const n=a.numberOfFrames,hz=a.sampleRate,ch=a.numberOfChannels;info.hz=hz;info.can=ch;
const X=new Float32Array(n);if(ch>=6)a.copyTo(X,{format:'f32-planar',planeIndex:2});else{a.copyTo(X,{format:'f32-planar',planeIndex:0});if(ch>1){if(w.tmp.length!==n)w.tmp=new Float32Array(n);a.copyTo(w.tmp,{format:'f32-planar',planeIndex:1});for(let q=0;q<n;q++)X[q]=(X[q]+w.tmp[q])/2}}w.p.prend(X,a.timestamp/1e6,hz)}catch(e){err??=e}finally{a.close()}}});w.dec.configure(cfg);actifs.push(w)};
const fermeP=w=>{actifs=actifs.filter(x=>x!==w);const q=w.dec.flush().then(()=>{w.dec.close();return w.p.fin()});q.catch(e=>{err??=e});fins.push(q)};
const lit=new Uint8Array(await f.slice(4,8).arrayBuffer());await(String.fromCharCode(...lit)==='ftyp'?mp4:mkv)(f,async(P,duree)=>{info.duree=Math.round(duree);son=P.filter(p=>p.type===2)[0];if(!son)throw Error('aucune piste son');son.garde=true;info.pistes=P.filter(p=>p.type===2).map(p=>`${p.codec} ${p.can||1}c`).join('+');
const cod=/AAC/.test(son.codec)?'mp4a.40.2':/OPUS/.test(son.codec)?'opus':/MPEG\/L3/.test(son.codec)?'mp3':/EAC3/.test(son.codec)?'ec-3':/AC3/.test(son.codec)?'ac-3':'';
cfg={codec:cod,sampleRate:son.hz||48000,numberOfChannels:son.can||2,...(son.prive&&/AAC|OPUS/.test(son.codec)&&{description:son.prive})};if(!cod||!(await AudioDecoder.isConfigSupported(cfg)).supported)throw Error('son non lisible : '+son.codec);
},
b=>{if(err)throw err;if(b.pi===son){const d=1024/(son.hz||48000);b.D.forEach((x,q)=>{const t=b.t+q*d;for(const w of[...actifs])if(t>w.f[1]+1.2)fermeP(w);while(i<F.length&&t>F[i][0]-1.2)ouvreP(F[i++]);for(const w of actifs)w.dec.decode(new EncodedAudioChunk({type:'key',timestamp:Math.round(t*1e6),data:x}))})}},avance);
[...actifs].forEach(fermeP);for(const p of fins)R.push(await p);if(err)throw err;if(!R.length)throw Error('aucun passage lu');
const D=R.flatMap(r=>r[1]),n=D.reduce((a,x)=>a+x.length,0),U=new Uint8Array(n);let q=0;for(const x of D){U.set(x,q);q+=x.length}info.w=R.map(([t,P])=>[t,P.map(x=>x.length)]);info.lot=O.lot();return{info,U}}
function zip(F){const cr=d=>{let c=-1;for(const x of d){c^=x;for(let k=0;k<8;k++)c=c>>>1^(c&1?0xEDB88320:0)}return(c^-1)>>>0},L=[],D=[];let o=0;
const e=(n,f)=>{const v=new DataView(new ArrayBuffer(n));f(v);return new Uint8Array(v.buffer)};
for(const[nom,d]of F){const n=new TextEncoder().encode(nom),c=cr(d),com=(v,i)=>{v.setUint16(i,20,true);v.setUint16(i+8,0x5D9E,true);v.setUint32(i+10,c,true);v.setUint32(i+14,d.length,true);v.setUint32(i+18,d.length,true);v.setUint16(i+22,n.length,true)};
L.push(e(30,v=>{v.setUint32(0,0x04034B50,true);com(v,4)}),n,d);D.push(e(46,v=>{v.setUint32(0,0x02014B50,true);v.setUint16(4,20,true);com(v,6);v.setUint32(42,o,true)}),n);o+=30+n.length+d.length}
const t=D.reduce((a,x)=>a+x.length,0);return new Blob([...L,...D,e(22,v=>{v.setUint32(0,0x06054B50,true);v.setUint16(8,F.length,true);v.setUint16(10,F.length,true);v.setUint32(12,t,true);v.setUint32(16,o,true)})],{type:'application/zip'})}
/* Séries : l'essai d'abord, puis tout le reste */
const serieDe=e=>e.replace(/-s\d+e\d+$/,''),num=e=>+e.match(/e(\d+)$/)[1];
const tous=()=>[...new Set(O.W().flatMap(m=>m.sc.map(s=>s.ep)))].filter(O.a).sort((a,b)=>serieDe(a)<serieDe(b)?-1:serieDe(a)>serieDe(b)?1:num(a)-num(b));
const liste=()=>choixS==='essai'?tous().filter(e=>serieDe(e)==='the-good-wife').slice(0,3):choixS?tous().filter(e=>serieDe(e)===choixS):tous();
async function lance(){if(enRoute)return;enRoute=true;arret=false;motif={};try{verrou=await navigator.wakeLock?.request('screen')}catch{}try{for(const ep of liste()){if(arret)break;if(FAITS[ep])continue;etape=O.titre(ep);page();try{const r=await releve(ep);await tx('readwrite',s=>s.put(r,ep));FAITS[ep]=r.U.length}catch(e){if(arret)break;console.warn(ep,e);motif[ep]=String(e.message||e)}}}finally{enRoute=false;verrou?.release?.().catch(()=>{});verrou=null;page()}}
const paquets=()=>{const L=[];let n=0;for(const e of liste())if(FAITS[e]){if(!L.length||n+FAITS[e]>LOT){L.push([]);n=0}L[L.length-1].push(e);n+=FAITS[e]}return L};
async function enregistre(k){const z=$('vos');try{const L=paquets()[k],I={v:1,ep:{}},F=[];for(const e of L){const r=await tx('readonly',s=>s.get(e));I.ep[e]=r.info;F.push([e+'.opus',r.U])}F.push(['infos.json',new TextEncoder().encode(JSON.stringify(I))]);
const nom=`oreille-voix-${choixS||'tout'}${paquets().length>1?'-'+(k+1):''}.zip`,u=URL.createObjectURL(zip(F)),a=document.createElement('a');a.href=u;a.download=nom;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),6e4);z.innerHTML=`<p><b>${esc(nom)} est dans tes téléchargements.</b> Joins-le à la conversation avec Claude, avec le bouton +.</p>`}catch(e){z.innerHTML='<p>Échec : '+esc(String(e.message||e))+'</p>'}}
function page(){if(box.hidden)return;const E=liste(),f=E.filter(e=>FAITS[e]).length,r=E.filter(e=>motif[e]),T=[...new Set(tous().map(serieDe))],P=paquets();
box.innerHTML=`<button class="lnk" data-a="regl" style="margin-top:0">‹ Réglages</button><h1>Caler d'après les voix</h1><p>Ton téléphone copie le son des répliques dans un fichier. Tu le joins à la conversation, et Claude situe chaque phrase mot par mot. Rien à écouter.</p>`+
(enRoute?`<p><b id="voe" role="status">${esc(etape)}</b></p><p class="dim">${f} sur ${E.length} faits. Laisse cette page ouverte et l'écran allumé.</p><button class="full" data-q="stop">Mettre en pause</button>`
:`<label for="vsel">Quels épisodes ?</label><select id="vsel"><option value="essai">Essai : The Good Wife, 3 premiers épisodes</option>${T.map(t=>`<option value="${t}"${t===choixS?' selected':''}>${esc(O.titre(t+'-s1e1').split(',')[0])}</option>`).join('')}<option value=""${choixS?'':' selected'}>Tout</option></select>`+
(f<E.length?`<button class="go full" data-q="lance" style="margin-top:10px">${f?'Continuer':'Copier les voix'}</button><p class="dim">${pl(E.length-f,'épisode')}, une minute environ par épisode.</p>`:E.length?'':'<p>Aucune vidéo de cette série sur ce téléphone.</p>')+
(f?`<h2 style="margin-top:22px">Fichier${P.length>1?'s':''} à joindre</h2>${P.map((L,k)=>`<button class="${f<E.length?'':'go '}full" data-q="f${k}" style="margin-top:8px">Enregistrer${P.length>1?` le fichier ${k+1} sur ${P.length}`:' le fichier'} (${(L.reduce((a,e)=>a+FAITS[e],0)/1e6).toLocaleString('fr-FR',{maximumFractionDigits:1})} Mo)</button>`).join('')}<div id="vos" role="status"></div>`:''))+
(r.length?`<h2 style="margin-top:22px">Épisodes non copiés</h2><p>${r.map(e=>esc(O.titre(e)+' : '+motif[e])).join('<br>')}</p>`:'');
if($('vsel'))$('vsel').onchange=e=>{choixS=e.target.value;page()}}
box.addEventListener('click',e=>{const q=e.target.closest('[data-q]')?.dataset.q;if(!q)return;if(q==='lance')lance();else if(q==='stop'){arret=true}else if(q[0]==='f')enregistre(+q.slice(1))});
return{async ouvre(){page();try{const d=await base(),t=d.transaction('v').objectStore('v'),K=await new Promise((o,n)=>{const q=t.getAllKeys();q.onsuccess=()=>o(q.result);q.onerror=()=>n(q.error)});d.close();for(const k of K){const r=await tx('readonly',s=>s.get(k));if(r.info.lot===O.lot())FAITS[k]=r.U.length}}catch(e){console.warn(e)}page()},quitte(){arret=true}}};
