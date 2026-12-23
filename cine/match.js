// Croise un texte anglais avec la liste de vocabulaire. Sert dans la page et dans les tests.
const Match=(()=>{
const IRR='be am is are was were been being|have has had having|do does did done doing|go goes went gone|take took taken|get got gotten|make made|give gave given|come came|keep kept|hold held|leave left|lose lost|find found|tell told|think thought|bring brought|buy bought|catch caught|teach taught|fight fought|seek sought|feel felt|fall fell fallen|rise rose risen|arise arose arisen|write wrote written|drive drove driven|ride rode ridden|speak spoke spoken|break broke broken|steal stole stolen|freeze froze frozen|choose chose chosen|wear wore worn|tear tore torn|bear bore borne born|swear swore sworn|grow grew grown|know knew known|throw threw thrown|draw drew drawn|blow blew blown|fly flew flown|see saw seen|eat ate eaten|shake shook shaken|forsake forsook forsaken|begin began begun|drink drank drunk|sing sang sung|sink sank sunk|swim swam swum|ring rang rung|spring sprang sprung|shrink shrank shrunk|run ran|win won|stand stood|understand understood|withstand withstood|sit sat|lie lay lain lying|lay laid|pay paid|say said|sell sold|send sent|spend spent|lend lent|bend bent|build built|deal dealt|mean meant|meet met|lead led|feed fed|breed bred|bleed bled|flee fled|read|hear heard|light lit|shoot shot|strike struck stricken|stick stuck|sting stung|swing swung|cling clung|hang hung|dig dug|spin spun|weave wove woven|tread trod trodden|bind bound|wind wound|grind ground|hide hid hidden|bite bit bitten|forget forgot forgotten|forgive forgave forgiven|forbid forbade forbidden|sleep slept|sweep swept|weep wept|creep crept|leap leapt|dwell dwelt|slide slid|show showed shown|sew sewn|sow sown|undergo underwent undergone|undertake undertook undertaken|overcome overcame|withdraw withdrew withdrawn|become became|shed|set|put|cut|let|hit|hurt|cast|cost|shut|spread|split|burst|quit|thrust'.split('|').map(s=>s.split(' '));
const irr=new Map(IRR.map(a=>[a[0],a]));
const POSS=['my','your','his','her','its','our','their',"one's"],SELF=['myself','yourself','himself','herself','itself','ourselves','yourselves','themselves','oneself'];
const GAP=new Set(['sb','sth','swh','sb/sth','sth/sb',"sb's","sth's",'somebody','something','someone']);
const PART=new Set('up down out off in on over away back through along apart aside forward around about by'.split(' '));
const SMALL=new Set('a an the to of in on at by for with from up down out off and or as it be is not no do that this into over about'.split(' '));
const PRON=new Set('it him her them me you us this that these those one everything everyone myself himself herself itself themselves'.split(' ')),DET=new Set('a an the my your his her its our their this that these those some any all'.split(' '));
const dbl=w=>/^[^aeiou]*[aeiou][bdgklmnprt]$/.test(w)||/(mit|fer|cur|pel|gret|bel|vel|trol)$/.test(w);
function verb(w){
  const s=new Set(irr.get(w)||[w]);s.add(w);
  s.add(/(s|x|z|ch|sh|o)$/.test(w)?w+'es':/[^aeiou]y$/.test(w)?w.slice(0,-1)+'ies':w+'s');
  const d=dbl(w)?w+w.slice(-1):w,e=/[^eoy]e$/.test(w)?w.slice(0,-1):w;
  s.add((e!==w?e:d)+'ing');
  if(!irr.has(w))s.add(/e$/.test(w)?w+'d':/[^aeiou]y$/.test(w)?w.slice(0,-1)+'ied':d+'ed');
  return s;
}
const noun=w=>new Set([w,/(s|x|z|ch|sh)$/.test(w)?w+'es':/[^aeiou]y$/.test(w)?w.slice(0,-1)+'ies':w+'s']);
function patterns(v){
  const out=[];let m=v.m.toLowerCase().replace(/[’]/g,"'").replace(/\(-\)/g,'-'),extra=[];
  m=m.replace(/\(([^)]*)\)/g,(_,c)=>{if(v.n==='verb'&&/^[a-z]+(?:[,/] ?[a-z]+)+$/.test(c)&&!/\b(at|on|to|for|in|of|with|from|by|about|over|sb|sth)\b/.test(c))extra=c.split(/[,/] ?/);return ' '});
  for(let alt of m.split(/ \/ |;/)){
    let w=alt.replace(/[…!?.,"]/g,' ').trim().split(/\s+/).filter(Boolean);
    const isV=v.n==='verb'&&w[0]==='to';
    if(w[0]==='to'&&w.length>1)w.shift();
    if(w[0]==='be'&&w.length>1)w.shift(),w.be=1;
    if(['a','an','the','a/an'].includes(w[0])&&w.length>1)w.shift();
    let p=[];
    w.forEach((t,i)=>{
      if(GAP.has(t)||/^(sb|sth)\//.test(t)){p.push(0);return}
      if((t==='doing'||t==='do')&&i&&i===w.length-1||t==='doing'){p.push(0);return}
      if(t==="one's"){p.push(new Set(POSS));return}
      if(t==='oneself'){p.push(new Set(SELF));return}
      const s=new Set();
      for(const a of t.split('/')){if(!a)continue;
        const f=i===0&&isV&&!w.be?verb(a):i===w.length-1&&v.n==='noun'?noun(a):[a];
        for(const x of f)s.add(x)}
      if(i===0&&isV)extra.forEach(x=>s.add(x));
      p.push(s)});
    while(p.length&&!p[p.length-1])p.pop();while(p.length&&!p[0])p.shift();
    if(!p.length||p.length===1&&[...p[0]].some(x=>SMALL.has(x)||/^(do|have|get|make|take|go|be|come|let|put|say)$/.test(x)))continue;
    // verbe à particule séparable : « round up sb » accepte aussi « round them up »
    if(isV&&p.length===2&&p[1]&&[...p[1]].every(x=>PART.has(x))&&/\b(sb|sth)\b/.test(alt))p=[p[0],1,p[1]];
    if(p.length===3&&p[1]===0&&p[2]&&[...p[2]].every(x=>PART.has(x)))p[1]=1;
    out.push(p);
  }
  return out;
}
function index(vocab){
  const ix=new Map();
  vocab.forEach((v,i)=>patterns(v).forEach(p=>{for(const f of p[0]){let a=ix.get(f);if(!a)ix.set(f,a=[]);a.push([i,p])}}));
  return ix;
}
const clean=t=>t.replace(/\r/g,'').replace(/[’‘]/g,"'").replace(/<[^>]+>/g,'').replace(/^\d+\n(?=\d\d:)/gm,'').replace(/^\d\d:\d\d:\d\d[,.]\d+ --> .*$/gm,'');
function run(raw,ix){
  const text=clean(raw),tk=[],re=/[A-Za-z]+(?:['-][A-Za-z]+)*/g;let x;
  while(x=re.exec(text)){const w=x[0].toLowerCase();tk.push([w.replace(/'s$/,''),x.index,x.index+x[0].length])}
  const same=(i,j)=>!/[.!?;:,]|--/.test(text.slice(tk[i][2],tk[j][1]));
  const fit=(p,i,k)=>{ // renvoie l'indice du dernier mot reconnu, ou -1
    if(k===p.length)return i-1;
    const t=p[k];
    if(t===0||t===1){for(let g=t?0:1;g<=(t?3:4)&&i+g<tk.length;g++){if(t&&g===1&&!PRON.has(tk[i][0])||t&&g>1&&!DET.has(tk[i][0]))continue;const r=fit(p,i+g,k+1);if(r>=0)return r}return -1}
    return i<tk.length&&t.has(tk[i][0])?fit(p,i+1,k+1):-1};
  const hits=new Map();
  for(let i=0;i<tk.length;i++){const c=ix.get(tk[i][0]);if(!c)continue;
    for(const [id,p] of c){const e=fit(p,i+1,1);if(e<0||e>i&&!same(i,e))continue;
      let h=hits.get(id);if(!h)hits.set(id,h=[]);if(!h.length||h[h.length-1][0]!==tk[i][1])h.push([tk[i][1],tk[e][2]])}}
  return {text,hits,words:tk.length};
}
function around(text,[a,b],max=170){
  let s=a,e=b;while(s>0&&a-s<max&&!/[.!?]["”']?\s/.test(text.slice(s-2,s+1))&&text.slice(s-2,s)!=='\n\n')s--;
  while(e<text.length&&e-b<max&&!/[.!?]/.test(text[e-1]||'')&&text.slice(e,e+2)!=='\n\n')e++;
  const f=t=>t.replace(/\s+/g,' ');
  return [(a-s>=max?'…':'')+f(text.slice(s,a)).trimStart(),f(text.slice(a,b)),f(text.slice(b,e)).trimEnd()+(e-b>=max?'…':'')];
}
return {index,run,around,patterns};
})();
if(typeof module!=='undefined')module.exports=Match;
