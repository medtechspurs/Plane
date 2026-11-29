const VER=(require('fs').readFileSync(__dirname+'/flight-808.html','utf8').match(/class="ver">(v[0-9.]+)</)||[])[1]||'';
const fs=require('fs'); const T=require('./stub.js'); const all=T.allLines();
const ids=new Set(all.map(l=>l.id)); if(ids.size!==all.length) throw new Error("hash collision");
const R=require('path').join(__dirname,'..')+'/'; fs.mkdirSync(R+'voice',{recursive:true}); fs.mkdirSync(R+'tools',{recursive:true});
fs.writeFileSync(R+'voice/lines.json',JSON.stringify(all.map(({id,who,text,kind,speed})=>speed?({id,who,text,kind,speed}):({id,who,text,kind})),null,0).replace(/\},\{/g,'},\n{'));
const names={me:"The Marshal (narrator, player character)",rook:"Tobias Rook, CEO",dana:"Dana Voss, chief of staff",tiny:"Tiny, bodyguard",perrin:"Felix, analyst",marisol:"Sofia, flight attendant",chase:"Chase, 22, crypto (row 17)",alice:"Alice (row 17)",maid:"Tess, maid of honor (row 6)",bride:"Megan, the bride (row 7)",con1:"Consultant one (row 10)",con2:"Consultant two (row 11)",hus:"Walt, retired (row 14)",wife:"June, retired (row 14)",film:"Kenzie, filming herself (row 25)",posh:"First class passenger",paxm:"Passenger, man",paxf:"Passenger, woman",clap:"The clapper (row 29)"};
let md="# Flight 808: every spoken line ("+VER+")\n\nGenerated from the game. Each bullet is one sentence and one audio clip. Edit lines in `index.html`, not here.\n\n";
const chars=all.reduce((a,l)=>a+l.text.length,0); md+=`Total: ${all.length} clips, ${chars} characters.\n\n`;
for(const w of Object.keys(names)){ const f=all.filter(l=>l.who===w&&l.kind!=="slot"), sl=all.filter(l=>l.who===w&&l.kind==="slot");
  md+=`## ${names[w]}\n\n${f.length} fixed sentences, ${sl.length} sentences with a slot (a name, row or direction).\n\n### Fixed\n\n`+f.map(l=>"- "+l.text).join("\n")+"\n\n";
  if(sl.length){ md+="### With a slot (every combination is rendered)\n\n"+sl.map(l=>"- "+l.text).join("\n")+"\n\n" } }
fs.writeFileSync(R+'SCRIPT.md',md);
console.log(all.length,chars,all.filter(l=>l.kind!=="slot").length,all.filter(l=>l.kind!=="slot").reduce((a,l)=>a+l.text.length,0));

const by={}; all.filter(l=>l.kind==="ambient").forEach(l=>{by[l.who]=(by[l.who]||0)+l.text.length}); console.log("ambient chars",by,Object.values(by).reduce((a,b)=>a+b,0));
