/* Sondage des coupures : module TEMPORAIRE. Fait écouter le moins de répliques possible pour savoir où les débuts et les fins sont mal placés.
   Écrit dans or_sondage (les réponses) et or_bords (réglage de la réplique jugée, comme « Ajuster le début ou la fin »). Ne touche ni à or_mots ni à VocabEN.
   Pour le retirer : supprimer ce fichier et, dans index.html, tout ce qui porte le mot « sonde » (repéré par SONDAGE).
   Nouveau tour (vérification après correction) : augmenter TOUR, ajuster PLAN, et au besoin remplir CIBLES (identifiants à faire entendre d'abord).
   Aucune réplique ici : les textes viennent des scènes installées sur l'appareil. */
window.SONDE=(O=>{
// Tour 3 : une réplique par épisode jamais entendu de The Good Wife (et quelques-unes autour des décalages trouvés), pour repérer les épisodes décalés en bloc ;
// un épisode décalé en appelle deux autres, à d'autres endroits.
const TOUR=3,CIBLES='terms-2 good-fit-1 a-challenge-2 an-adviser-advisor-1 robbery-1 clumsy-1 falsify-1 steady-1 short-story-1 to-narrow-down-1 collateral-damage-2 youth-1 a-deal-1 a-stash-1 weird-1 link-1 the-cornerstone-1 a-yard-mesure-1 an-item-objet-2'.split(' ');
// Épisodes déjà recalés à la main : deux répliques au moins, à des endroits différents
const RECALES=['the-good-wife-s1e6'];
const PLAN={'the-good-wife':[19,40]}; // [prévu, maximum], dans l'ordre d'écoute
// Jugées à l'oreille avant le sondage (27 décembre) ; la première est déjà corrigée dans le lot 32 : écart par rapport au réglage d'avant
const AVANT={'to-drop-out-of--2':[0,-.6],'a-challenge-1':[0,0]};
const{$,esc,get,put,pl}=O,box=$('sonde'),r1=x=>Math.round(x*10)/10;
const serie=s=>s.ep.replace(/-s\d+e\d+$/,'');
let R=get('sondage',{}),A=null,cur=null,pas=0,sens='',t0=0;
const sauve=()=>put('sondage',R);
/* Réponse R[id] = {j:'J' juste | '?' ne sait pas, d:[début, fin] en secondes ajoutées au réglage publié, h: suite des appuis, o: décalage d'épisode en vigueur, t: secondes passées, n: rang, tour, ep, a, z, k: son relevé} */

/* Ce qui peut distinguer une scène d'une autre. fz dit l'écart avec le sous-titre suivant (voir fins() dans tools/oreille.py). */
function prepare(){const L=[],m={},v={};O.W().forEach(w=>w.sc.forEach(s=>{L.push(s);m[s.ep]=Math.max(m[s.ep]||0,s.a)}));
const deb=s=>s.li.reduce((n,[e])=>n+e.length,0)/(s.z-s.a);for(const s of L)(v[serie(s)]??=[]).push(deb(s));for(const k in v)v[k].sort((a,b)=>a-b);
A={};for(const s of L){const g=serie(s),q=v[g],p=Math.min(2,Math.floor(3*s.a/m[s.ep])),e=s.fz>=.39?'s':'e',r=deb(s)<q[Math.floor(q.length/3)]?'l':deb(s)<q[Math.floor(2*q.length/3)]?'m':'r';
(A[g]??=[]).push({s,f:{ep:s.ep,pos:s.ep+p,tiers:'t'+p,gap:'g'+e,deb:'d'+r},c:e+r+p})}}
const cle=s=>s.ep+Math.round(s.z);
// Réponses utiles d'une série, avec les ajustements faits avant le sondage
function juges(g){const o=[];for(const x of A[g]||[]){const r=R[x.s.id];if(r){if(r.j==='J'&&r.tour===TOUR)o.push({x,d:r.d,n:r.n});continue}
if(TOUR>1)continue;const d=AVANT[x.s.id]||(O.regle(x.s).some(Boolean)?O.regle(x.s):null);if(d&&O.has(x.s))o.push({x,d,n:0})}return o.sort((a,b)=>a.n-b.n)}
const grave=d=>d.some(v=>v>.05||v<=-.35),petit=d=>!grave(d)&&d.some(v=>Math.abs(v)>.05);
function restants(g){const pris=new Set(Object.values(R).map(r=>r.ep+Math.round(r.z))),dej=new Set(juges(g).map(j=>j.x.s.id));
return(A[g]||[]).filter(({s})=>O.has(s)&&!s.j&&!R[s.id]&&!dej.has(s.id)&&!pris.has(cle(s))&&s.z-s.a>=1&&s.z-s.a<=8)}
const bloc=d=>d[0]*d[1]<0&&Math.min(Math.abs(d[0]),Math.abs(d[1]))>=.6;
// Épisodes décalés en bloc, avec moins de trois répliques entendues
function manque(g,J=juges(g)){const c={},b={};for(const j of J){const e=j.x.s.ep;c[e]=(c[e]||0)+1;if(bloc(j.d))b[e]=1}return Object.keys(b).filter(e=>c[e]<3).map(e=>[e,Math.min(3-c[e],restants(g).filter(x=>x.s.ep===e).length)]).filter(x=>x[1])}
function etat3(g){const J=juges(g),n=J.length,G=J.filter(j=>bloc(j.d)).length,C=restants(g).filter(x=>CIBLES.includes(x.s.id)).length,M=manque(g,J).reduce((a,x)=>a+x[1],0),e={g,n,G,P:0};
if(!(A[g]||[]).some(x=>O.has(x.s)))return{...e,fin:'absente',reste:0};return C+M?{...e,reste:C+M}:{...e,fin:G?'faux':'fiable',reste:0}}
function etat(g){if(TOUR===3)return etat3(g);const J=juges(g),n=J.length,[mi,ma]=PLAN[g],G=J.filter(j=>grave(j.d)).length,P=J.filter(j=>petit(j.d)).length,C=restants(g),e={g,n,G,P,C};
if(!(A[g]||[]).some(x=>O.has(x.s)))return{...e,fin:'absente',reste:0};
if(n>=mi&&!G&&P<2)return{...e,fin:'fiable',reste:0};
if(n>=mi&&G<3&&J.slice(-5).every(j=>!grave(j.d)&&!petit(j.d)))return{...e,fin:'presque',reste:0};
if(n>=ma||!C.length)return{...e,fin:G>2?'faux':'presque',reste:0};
return{...e,reste:Math.min(C.length,n<mi?mi-n:G>2?ma-n:Math.min(5,ma-n)),plus:n>=mi}}
/* Scène suivante : celle qui montre le plus de choses encore peu entendues. Un défaut attire une autre écoute dans le même épisode, à un autre endroit :
   mêmes écarts = épisode décalé ; écarts qui grandissent = dérive ; écarts sans suite = chaque réplique est imprécise. */
const POIDS={ep:3,pos:2,tiers:1.5,gap:2,deb:1};
function choisit(g){const J=juges(g),c={},bad={};if(TOUR===3){const R0=restants(g),m=manque(g,J)[0];if(!m)return CIBLES.map(i=>R0.find(x=>x.s.id===i)).find(Boolean)?.s;
const dj=J.filter(j=>j.x.s.ep===m[0]).map(j=>j.x.s.a),l=x=>Math.min(...dj.map(a=>Math.abs(a-x.s.a)));return R0.filter(x=>x.s.ep===m[0]).sort((a,b)=>l(b)-l(a))[0].s}for(const j of J){for(const k in j.x.f)c[j.x.f[k]]=(c[j.x.f[k]]||0)+1;if(grave(j.d))bad[j.x.s.ep]=1}
let best=null,bs=-1;for(const x of restants(g)){let v=CIBLES.includes(x.s.id)?99:0;for(const k in x.f)v+=POIDS[k]/(1+(c[x.f[k]]||0));
if(bad[x.s.ep]&&c[x.s.ep]<3&&!c[x.f.pos])v+=3;if(RECALES.includes(x.s.ep)&&(c[x.s.ep]||0)<2&&!c[x.f.pos])v+=5;v+=O.mix(x.s.id)/1e5;if(v>bs){bs=v;best=x}}return best?.s}
const suite=()=>{for(const g in PLAN){const e=etat(g);if(!e.fin){const s=choisit(g);if(s)return{g,s}}}return null};

/* Liste */
const DIT={fiable:'Aucun épisode décalé',presque:'Quelques défauts seulement',faux:'Des épisodes sont à recaler',absente:'Vidéo absente du téléphone'};
function duree(){const t=Object.values(R).map(r=>r.t).filter(t=>t>0).sort((a,b)=>a-b);return t.length<5?16:Math.max(8,Math.min(40,t.reduce((a,b)=>a+Math.min(b,60),0)/t.length))}
const mn=n=>{const m=Math.ceil(n*duree()/60);return m<2?'environ 1 min':`environ ${m} min`};
const fait=()=>Object.values(R).filter(r=>r.tour===TOUR).length;
function liste(){cur=null;prepare();O.stop();O.montre('sonde');const E=Object.keys(PLAN).map(etat),r=E.reduce((a,e)=>a+e.reste,0),nom=g=>O.SHOWS.find(s=>s[0]===g)[1],n=fait();
box.innerHTML=`<button class="lnk" data-q="regl" style="margin-top:0">‹ Réglages</button><h1>Sondage des coupures</h1>`+
(r?`<p><b>The Good Wife seulement :</b> je cherche les épisodes décalés en bloc. Touche « Juste » si tu entends la bonne phrase, même si le début ou la fin n\'est pas parfait. Tu peux arrêter quand tu veux, tout est gardé.</p><button class="go full" data-q="suite">${n?'Continuer':'Commencer'}</button><p class="dim" style="text-align:center;margin-inline:auto">Reste ${pl(r,'réplique')}, ${mn(r)}</p>`
:`<p>${n?'<b>C\'est fini, merci !</b> Copie tes réponses, puis colle-les dans la conversation avec Claude.':'Aucune réplique à écouter pour le moment.'}</p>`)+
(n?`<button class="${r?'':'go '}full" data-q="copier">Copier pour Claude</button><div id="soc" role="status">${r?'<p class="dim">À faire à la fin, ou avant si tu veux.</p>':''}</div>`:'')+
`<div style="margin-top:22px">${E.map(e=>`<div class="sig"><p><b>${esc(nom(e.g))}</b><br><span class="dim">${e.fin?DIT[e.fin]:e.plus?`${pl(e.reste,'réplique')} de plus pour comprendre, ${mn(e.reste)}`:`Reste ${pl(e.reste,'réplique')}, ${mn(e.reste)}`}</span></p>${e.n?`<span class="dim" style="flex:none">${e.n} faite${e.n>1?'s':''}</span>`:''}</div>`).join('')}</div>`}

/* Écoute */
const joue=()=>cur&&O.play(cur.s.a-.2-cur.d[0],cur.s.z+(cur.s.fz??.4)+cur.d[1]);
async function pose(g,s,d){cur={g,s,d:d||[...O.regle(s)],h:''};pas=0;sens='';t0=Date.now();O.stop();O.montre('sonde',true);dessine();const moi=cur,e=await O.ouvre(s);if(cur!==moi)return;if(e){liste();O.fail(e);return}const f=O.fichier();O.v.addEventListener('pause',()=>releve(s,f),{once:true});joue()}
const dit=()=>{const[x,y]=cur.d;if(Math.abs(x+y)<.05&&Math.abs(x)>.05)return`Tout l'extrait ${x>0?'avancé':'reculé'} de ${Math.abs(x).toLocaleString('fr-FR')} s.`;const f=(v,n,a)=>Math.abs(v)<.05?'':`${n} ${v>0?'allongé':'raccourci'}${a} de ${Math.abs(v).toLocaleString('fr-FR')} s. `;return f(cur.d[0],'Début','')+f(cur.d[1],'Fin','e')};
function dessine(){const e=etat(cur.g),der=fait()>0;
box.innerHTML=`<div class="top"><button class="lnk" data-q="liste" style="margin-top:0">‹ Arrêter</button><span class="dim" style="padding-top:12px">${esc(O.SHOWS.find(s=>s[0]===cur.g)[1])}, reste ${e.reste||1}</span></div>
${cur.s.li.map(([t])=>`<p class="en" lang="en" style="margin-top:4px">${esc(t)}</p>`).join('')}<p class="dim" id="sod" role="status" style="min-height:1.5em">${dit()}</p>
<button class="go full" data-q="juste">Juste</button><div class="row two" style="margin-top:8px"><button data-q="2+">Tout est trop tard</button><button data-q="2-">Tout est trop tôt</button></div><div class="row two" style="margin-top:8px"><button data-q="0+">Début coupé</button><button data-q="0-">Début trop long</button><button data-q="1+">Fin coupée</button><button data-q="1-">Fin trop longue</button></div>
<div class="row two" style="margin-top:8px"><button data-q="rejoue">Réécouter</button><button data-q="nsp">Je ne sais pas</button></div>${der?'<button class="lnk" data-q="avant">Revenir à la réplique précédente</button>':''}
<p class="dim">En cas de doute, mieux vaut entendre un peu de la phrase suivante que perdre une syllabe.</p>`}
// Un appui déplace de 0,2 s, puis 0,3 et 0,4 dans le même sens ; dans l'autre sens, la moitié du pas précédent
// Tout l'extrait plus tôt (2+) ou plus tard (2-), de 0,5 s
function glisse(s){const v=s==='+'?.5:-.5;cur.d=[r1(cur.d[0]+v),r1(cur.d[1]-v)];cur.h+='2'+s;pas=0;sens='';$('sod').textContent=dit();joue()}
function corrige(i,s){const c=i+s;if(sens===c)pas=Math.min(.4,pas+.1);else if(sens===i+(s==='+'?'-':'+'))pas=Math.max(.1,Math.floor(pas*5)/10);else pas=.2;sens=c;
const min=i?-(cur.s.z-cur.s.a)-(cur.s.fz??.4)+.4-Math.min(0,cur.d[0]):-(cur.s.z-cur.s.a)+.2,x=cur.d[i]+(s==='+'?pas:-pas);cur.d[i]=r1(Math.max(min,Math.min(3,x)));cur.h+=c;$('sod').textContent=dit();joue()}
function note(j){const s=cur.s,k=R[s.id]?.k||sons[s.id];R[s.id]={j,d:j==='J'?cur.d:[0,0],h:cur.h,o:O.off(s),t:Math.round((Date.now()-t0)/1000),n:1+Math.max(0,...Object.values(R).map(r=>r.n)),tour:TOUR,l:O.lot(),ep:s.ep,a:s.a,z:s.z,f:s.fz??.4,...(k&&{k})};sauve();
if(j==='J')O.regler(s,cur.d);avance()}
const avance=()=>{const x=suite();x?pose(x.g,x.s):liste()};
function avant(){const[id,r]=Object.entries(R).filter(e=>e[1].tour===TOUR).sort((a,b)=>b[1].n-a[1].n)[0]||[];if(!r)return;const x=Object.entries(A).flatMap(([g,L])=>L.map(x=>[g,x.s])).find(([,s])=>s.id===id);if(r.k)sons[id]=r.k;delete R[id];sauve();if(x)O.regler(x[1],[0,0]);x?pose(x[0],x[1],[...r.d]):liste()}

/* Son autour des deux coupures, relevé en silence par un second lecteur pendant la réponse : volume de la bande de la voix, une valeur toutes les 50 ms.
   Début : de a-0,8 à a+0,6. Fin : de z-1,2 à z+1,4 (temps des sous-titres, plus le décalage d'épisode). Un relevé manqué n'empêche rien. */
const sons={},file=[];let ctx=null,au=null,an=null,occupe=false,auUrl='';
const FEN=s=>[[s.a-.8,s.a+.6],[s.z-1.2,s.z+1.4]];
function releve(s,f){if(R[s.id]?.k||sons[s.id])return;if(f)file.push({s,f,o:O.off(s)});if(!occupe)tourne()}
async function tourne(){occupe=true;try{if(!ctx){ctx=new AudioContext();au=new Audio();au.preload='auto';const m=ctx.createMediaElementSource(au),h=ctx.createBiquadFilter(),b=ctx.createBiquadFilter(),g=ctx.createGain();an=ctx.createAnalyser();
h.type='highpass';h.frequency.value=250;b.type='lowpass';b.frequency.value=3500;an.fftSize=2048;g.gain.value=0;m.connect(h).connect(b).connect(an).connect(g).connect(ctx.destination)}
await ctx.resume();while(file.length){const x=file.shift();try{const k=await mesure(x);if(k){sons[x.s.id]=k;if(R[x.s.id]){R[x.s.id].k=k;sauve()}}}catch(e){console.warn('relevé',e)}}}catch(e){console.warn('relevé',e);file.length=0}occupe=false}
const attend=(e,ms)=>new Promise((ok,no)=>{const t=setTimeout(()=>no(Error(e)),ms);au.addEventListener(e,()=>{clearTimeout(t);ok()},{once:true})});
let auF=null;async function mesure({s,f,o}){if(auF!==f){if(auUrl)URL.revokeObjectURL(auUrl);auUrl=URL.createObjectURL(f);auF=f;const w=attend('loadedmetadata',8000);au.src=auUrl;await w}
const out=[];for(const[a,z]of FEN(s)){const n=Math.round((z-a)/.05),S=Array(n).fill(0),N=Array(n).fill(0),b=new Float32Array(1024),w=attend('seeked',8000);au.currentTime=Math.max(0,a+o-.3);await w;await au.play();
await new Promise(ok=>{const fin=Date.now()+(z-a+4)*1000,i=setInterval(()=>{const t=au.currentTime-o;an.getFloatTimeDomainData(b);const j=Math.floor((t-.011-a)/.05);if(j>=0&&j<n){let e=0;for(const v of b)e+=v*v;S[j]+=e/b.length;N[j]++}if(t>z+.05||Date.now()>fin){clearInterval(i);ok()}},12)});au.pause();
if(N.filter(Boolean).length<n*.7)return null;let p=0;out.push(S.map((v,j)=>{if(!N[j])return B[p];p=Math.max(0,Math.min(63,Math.round(10*Math.log10(v/N[j]+1e-9)+70)));return B[p]}).join(''))}
return out.join('.')}
const B='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'; // rang = décibels + 70

/* Texte pour Claude */
function texte(){const f=v=>v.toFixed(2).replace(/\.?0+$/,'')||'0',L=Object.entries(R).filter(e=>e[1].tour===TOUR).sort((a,b)=>a[1].n-b[1].n).map(([id,r])=>[id,r.ep,r.j,f(r.d[0]),f(r.d[1]),f(r.f),f(r.o),r.h,'t'+r.tour,'L'+r.l,r.k||''].join('|'));
prepare();const D=Object.keys(A).flatMap(g=>A[g]).filter(x=>!R[x.s.id]&&O.regle(x.s).some(Boolean)).map(x=>[x.s.id,x.s.ep,'réglée avant',...O.regle(x.s).map(f),f(x.s.fz??.4),f(O.off(x.s))].join('|'));
return['SONDAGE v1','scène|épisode|réponse|début|fin|fz|décalage épisode|appuis|tour|lot|son',...L,...D,'Séries : '+Object.keys(PLAN).map(g=>{const e=etat(g);return`${g} ${e.n} (${e.G} défauts) ${e.fin||'en cours'}`}).join(' ; '),'FIN'].join('\n')}
async function copier(){const c=texte(),z=$('soc');try{await navigator.clipboard.writeText(c);z.innerHTML='<p><b>Copié.</b> Dans la conversation avec Claude, appuie longuement dans la zone de message, touche « Coller », puis envoie.</p>'}catch{z.innerHTML='<p>Copie ce texte et colle-le dans la conversation :</p><textarea rows="5" readonly></textarea>';z.lastChild.value=c;z.lastChild.select()}}
box.addEventListener('click',e=>{const q=e.target.closest('[data-q]')?.dataset.q;if(!q)return;
if(q==='regl')O.regl();else if(q==='suite')avance();else if(q==='liste')O.liste();else if(q==='copier')copier();else if(!cur)return;else if(q==='juste')note('J');else if(q==='nsp')note('?');else if(q==='rejoue')joue();else if(q==='avant')avant();else if(q[0]==='2')glisse(q[1]);else corrige(+q[0],q[1])});
return{liste,joue,enCours:()=>!!cur,quitte:()=>{cur=null}}});
