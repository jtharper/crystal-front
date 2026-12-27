'use strict';
/* ---------- the campaign: characters, missions, intelligence ----------
   What happens in each mission, as data and scripts for campaign.js. Places are tiles: x to the right, y down, base corners as in core.js.
   The player is always side 0 and starts at the bottom left. */
const CAST={
  brandt:{name:'Marshal Brandt',role:'Vanguard command',pic:'brandt',fem:true,pitch:.86,rate:1},
  sami:{name:'Sami Keroua',role:'Field engineer',pic:'sami',pitch:1.12,rate:1.08},
  kadlec:{name:'The Foreman',role:'Iron Syndicate',pic:'kadlec',fem:true,pick:1,pitch:.72,rate:.98},
  lund:{name:'The Archivist',role:'Helix Collective',pic:'lund',fem:true,pick:2,pitch:1.2,rate:.9},
  echo:{name:'Commander {name}',role:'Origin unknown',pic:'echo',pitch:.4,rate:.82}};
const ACTS=[{name:'Hold the line',fac:0},{name:'The wrong side of the gate',fac:1},{name:'What the ground remembers',fac:2}];
/* acts that are written but not built yet: marks on the campaign map */
const LATER=[{act:'Act 2',pos:[47,69]},{act:'Act 3',pos:[63,33]},{act:'Crater Rim',pos:[55,49]}];
const INTEL={
  surveyA:{title:'Survey 114, west village',text:'Fourteen houses, one well, one chapel. The chapel roof is broken in two places on the south side. Surveyed on foot. S. Keroua.'},
  surveyB:{title:'Survey 115, east village',text:'Fourteen houses, one well, one chapel. The chapel roof is broken in two places on the south side. I checked twice that I had crossed the river. S. Keroua.'},
  evac:{title:'Evacuation order, Crater Rim',text:'Twenty-two years old and stamped twice. "Gates close at 0600. Persons outside the line after 0600 are to be recorded as lost." The second stamp is a signature: Capt. O. Brandt.'},
  roads:{title:'Syndicate work rota',text:'A shift list. Names, trades, and years of service. Every person on it worked at Crater Rim, and every person on it is recorded as lost.'},
  spike:{title:'Spike measurements',text:'The four Spikes are the same height to the millimetre and the same age to the day. There are no tool marks. In profile they match a type of deep drill head that went out of production twenty-two years ago.'},
  helix:{title:'Helix field note',text:'"It does not grow. It remembers, and what we call growth is recall. Please keep the guns away from it. It is a very good student." Unsigned.'},
  post:{title:'Post Nine, last entry',text:'"Column at the wire, 0410. Our markings, no colours. Their lead tank flashed today\'s recognition code before we did. Asked for their unit. They read ours back to us."'},
  gate:{title:'Gate protocol',text:'"In the event of contact with unidentified forces in Vanguard equipment, the line is to be closed at once. Units forward of the line are not to be informed." Dated eleven months ago.'}};
/* which part of the arsenal a mission allows */
const KIT1='power refinery barracks guard turret rifle eng',KIT2='power refinery barracks factory guard turret repair rifle rocket gren eng tank buggy mlrs harv',
  KIT3=KIT2+' airfield gunship tech missile htank',KIT4=KIT3+' bomber arty sniper mcv shield';
const allowKit=(m,k)=>{for(const t of k.split(' '))m.allow.add(t)};
/* factions and colours by their place in FACTIONS and COLORS */
const F_VAN=0,F_SYN=1,F_HEL=2,RED=0,YELLOW=1,GREEN=2,BLUE=3,ORANGE=6,WHITE=8;

const MISSIONS=[
/* ================================================================== 1: a small force finds the way home, then a base and a first enemy camp */
{key:'quiet',no:1,title:'Quiet Sector',place:'Verdant Valley',map:'valley',pos:[14,60],credits:2600,start:[36,64],intel:['surveyA','surveyB'],
 text:'Outpost Four has gone off the air. Take a patrol home, put the base back to work and push the raiders back over the river.',
 goals:['Relieve Outpost Four','Rebuild the base','Destroy the Syndicate camp across the river'],
 after:'The west bank is quiet again. Nobody at command has an answer for Sami\u2019s survey.',
 sides:[{fac:F_VAN,col:BLUE,corner:0,yard:1},{fac:F_SYN,col:RED,corner:3,name:'Raiders'}],
 brief:[['brandt','Commander {name}. Welcome to the quiet end of the Crystal Front. Twenty-two years of war, and this stretch of river has never once made the news.'],
  ['brandt','An hour ago Outpost Four stopped reporting. I expect a tired radio operator. If it is the Iron Syndicate instead, remind them which bank is ours.'],
  ['sami','Sami Keroua, field engineer. I keep your lights on and I draw the maps. The road home is clear, Commander. It was clear an hour ago, anyway.']],
 setup(m){
  m.build('power',0,10,97);m.patrol=m.squad('rifle*2 rocket tank',0,36,64,{face:Math.PI*.75});
  m.raid=m.squad('rifle*'+m.n(2)+' buggy',1,14,94,{face:-.8});m.block=m.squad('rifle*'+m.n(1),1,24,82,{face:-.8});
  m.build('yard',1,99,98,2);m.build('power',1,103,94);m.build('power',1,95,103);m.ref=m.build('refinery',1,95,93);m.build('barracks',1,91,99,1);m.build('factory',1,98,86,3);
  m.build('guard',1,88,90);m.build('guard',1,88,97);m.build('turret',1,91,86);
  m.guards=m.squad('rifle*'+m.n(3)+' rocket*'+m.n(1)+' tank*'+m.n(1),1,89,94,{face:Math.PI});m.river=m.squad('rifle*'+m.n(2)+' buggy',1,59,92,{face:Math.PI});
  m.cache('surveyA',37,74,'Survey');m.cache('surveyB',74,74,'Survey')},
 *script(m){
  yield 1.5;m.obj('home','Reach Outpost Four',{at:[13,95]});
  yield m.talk(['sami','Outpost Four is down the road to the south-west. Somebody has parked a barricade on it. They were not on my map.']);
  yield ()=>m.near(0,14,95,17).length>0;
  m.radio('sami','Syndicate raiders in the yard! They are going through our stores.');m.done('home');m.obj('clear','Clear the raiders out of the outpost',{at:()=>m.raid.find(u=>!u.dead)});
  m.hunt(m.raid);yield ()=>m.raid.every(u=>u.dead);
  m.done('clear');allowKit(m,KIT1);
  yield m.talk(['brandt','Good. You have a Command Yard and a power plant. Build me an outpost worth raiding.']);
  m.obj('ref','Build a Refinery');yield ()=>m.count(0,'refinery')>0;m.done('ref');
  m.obj('bar','Build a Barracks and train two Trooper squads');const had=m.count(0,'rifle');
  yield ()=>m.count(0,'barracks')>0;m.radio('sami','The green stuff grows back when you leave it alone, by the way. Exactly the same shape every time. I have always found that rude.');
  yield ()=>m.count(0,'rifle')>=had+2;m.done('bar');
  m.go(waves1(m));m.obj('spike','Capture the Crystal Spike with a Field Engineer',{bonus:true,at:()=>nearestCap(m,'spike',20,71)});m.go(whenCap(m,'spike',20,71,'spike',()=>m.radio('sami','The Spike is ours, and it pays. Nobody knows who put them up. No one ever claimed them.')));
  yield 8;yield m.talk(['brandt','The Syndicate has a camp on the east bank. You will need armour to take it. Build a War Factory.']);
  for(const t of ['factory','tank','buggy','rocket','harv','repair'])m.allow.add(t);
  m.obj('fac','Build a War Factory');yield ()=>m.count(0,'factory')>0;m.done('fac');
  m.reinforce('tank*2 rocket',4,72,[16,88]);m.radio('brandt','Two tanks from the reserve. Bring them back with the paint on.');
  m.obj('ford','Take the river crossing',{at:[57,95]});yield ()=>m.river.every(u=>u.dead)&&m.near(0,57,94,9).length>0;m.done('ford');
  m.obj('camp','Destroy the Syndicate camp',{at:()=>m.camp(1)[0]});m.obj('refb','Capture the Syndicate Refinery instead of destroying it',{bonus:true,at:()=>m.ref&&!m.ref.dead&&m.ref});
  m.go(function*(){yield ()=>m.ref.dead||m.ref.side===0;if(m.ref.side===0){m.done('refb');m.radio('brandt','You kept their Refinery? Thrift. I approve.');m.pay(1000)}else m.fail('refb')}());
  m.go(function*(){yield ()=>m.near(0,74,74,16).length>0;yield m.talk(['sami','Commander, look at that village. The chapel roof is broken in two places. South side.'],['sami','So is the one behind our base. I drew it this morning. It is the same roof.'],['brandt','Two old villages, Keroua. They used one architect. Carry on.'])}());
  yield ()=>m.camp(1).length===0;m.done('camp');m.fail('refb');m.hunters=[];
  yield 2;yield m.talk(['brandt','The camp is gone and the sector is quiet. That is all I ever ask of it.'],['sami','I measured the wells too, Marshal. I will put it in a report.'],['brandt','You do that.']);m.win()}},
/* ================================================================== 2: hold a crossroads while people leave */
{key:'roads',no:2,title:'Four Roads Out',place:'Crossroads',map:'cross',pos:[26,79],needs:['quiet'],credits:4000,start:[15,64],intel:['evac','roads'],
 text:'The Front is moving and the town at the Crossroads has to leave before it arrives. Keep one road open for the transports.',
 goals:['Secure the Radar Tower','Bring four of six transports out','Hold until the last convoy is gone'],
 after:'The transports are through the gate. The Foreman\u2019s question went into the log, and somebody took it out again.',
 sides:[{fac:F_VAN,col:BLUE,corner:0,yard:1,team:1},{fac:F_SYN,col:RED,corner:1,ai:1,yard:1,max:24,team:2,name:'Syndicate, north'},{fac:F_SYN,col:ORANGE,corner:3,team:2,name:'Syndicate, east'},{fac:F_VAN,col:YELLOW,corner:2,team:1,name:'Civilians'}],
 brief:[['brandt','The crystal is eight kilometres from the Crossroads and it will not stop for a town. Three convoys leave today by the north-west road.'],
  ['brandt','The Syndicate wants that town empty as well, and is less patient about it. Two of their columns are close. Take the Radar Tower first, so that you can see them come.'],
  ['sami','The transports are our own Crawlers with benches bolted in. Slow, thin and full of families. Please stand in front of them, not behind them.']],
 setup(m){allowKit(m,KIT2);
  m.build('power',0,10,68);m.build('power',0,5,67);m.build('refinery',0,13,69);m.build('barracks',0,9,64);m.build('guard',0,18,66);
  m.squad('rifle*2 rocket*1 tank*2 eng',0,16,63,{face:-.8});
  m.tower=nearestCap(m,'radar',41,41);m.squad('rifle*'+m.n(2)+' rocket',1,43,40,{face:2.4});
  m.build('power',2,74,74);m.build('barracks',2,69,70);m.build('power',2,74,68);m.build('guard',2,65,69);m.build('turret',2,67,65);m.guns=m.squad('arty*2 rifle*'+m.n(2),2,70,66,{face:-2.4});
  m.cache('evac',46,50,'Archive');m.cache('roads',34,28,'Papers');m.out=0;m.dead=0},
 *script(m){
  yield 1.5;m.obj('tower','Capture the Radar Tower in the town',{at:()=>m.tower});
  m.obj('all','Lose no transport',{bonus:true});m.obj('guns','Destroy the eastern camp',{bonus:true,at:()=>m.camp(2)[0]});
  m.go(function*(){yield ()=>m.camp(2).length===0;m.done('guns');m.radio('brandt','That camp was one of theirs we never found. You have earned some armour.');m.reinforce('tank*2 mlrs',3,46,[14,58])}());
  m.radio('sami','I have come along with the tools. Walk me to the Tower and it is ours. Any Field Engineer will do, but I am better company.');
  m.timer(150,'First convoy');yield ()=>m.tower.side===0||m.clock.t<=0;
  if(m.tower.side===0){m.done('tower');m.radio('sami','Tower is up. I can see all four roads.')}else m.go(function*(){yield ()=>m.tower.side===0;m.done('tower')}());
  m.obj('conv','Bring at least 4 transports out (0 of 6 out)',{at:[11,13],tag:'Exit'});
  const gate=()=>{for(const u of m.own(3,'mcv')){const p=m.p(11,13);if(Math.hypot(u.x-p.x,u.y-p.y)<T*4.5){u.dead=true;u.silent=true;m.out++;m.text('conv',`Bring at least 4 transports out (${m.out} of 6 out)`);msg('Transport out: '+m.out+' of 6','ok')}}};
  m.go(function*(){for(;;){gate();const lost=m.sent-m.out-m.count(3,'mcv');if(lost>m.dead){m.dead=lost;m.fail('all');msg('Transport lost','bad');if(m.dead===1)m.radio('sami','We lost one. We lost a whole one.');if(m.dead>2){m.lose('Three transports were lost on the road.');return}}yield .5}}());m.sent=0;
  const raids=[[['rifle*2 buggy',60,24,[30,34]]],[['rifle*2 rocket tank',62,30,[34,34]],['rifle*2 buggy',40,6,[22,24]]],[['rifle*3 rocket*2 tank*2',62,28,[32,32]],['gren*1 rifle*2 buggy*2',44,6,[22,22]]]];
  for(let c=0;c<3;c++){
   yield ()=>m.clock.t<=0;const L=m.squad('mcv*2',3,40+c%2*2,44);m.sent+=2;L.forEach((u,i)=>{u.goal=null;setPath(u,m.p(11+i,13+i).x,m.p(11+i,13+i).y);m.hero(u,'Transport')});
   m.look(36,38);m.radio('brandt',['First convoy is rolling. North-west road, all the way to the edge of the map.','Second convoy. The Syndicate has seen this trick now, so expect company.','Last convoy. When these two are out, so are you.'][c]);
   m.go(function*(){for(;;){yield 4;for(const u of L)if(!u.dead&&!u.path){const p=m.p(11,13);setPath(u,p.x,p.y)}if(L.every(u=>u.dead))return}}());
   yield 6;for(const [ty,x,y,to] of raids[c]){const X=m.attack(ty,1,x,y,to);if(m.k>1)X.push(...m.attack('rifle rocket',1,x,y,to))}
   if(c===0){yield 25;yield m.talk(['kadlec','Commander. This is the Foreman, and I speak for the people you are shooting at. I have only one question.'],['kadlec','Ask your Marshal what happened to the last town she evacuated. Ask her how many trucks there were.'],['brandt','Keep this channel clear.'])}
   if(c<2)m.timer([165,165][c],['Second convoy','Last convoy'][c]);else m.timer(null)}
  yield ()=>m.sent===6&&m.count(3,'mcv')===0;yield .6;if(m.out<4)return;m.done('conv');m.done('all');
  yield m.talk(['brandt','That is everyone who is coming. Bring your people home, Commander.'],['sami','Marshal, how many trucks were there? The last time?'],['brandt','Not enough. Command out.']);m.win()}},
/* ================================================================== 3: islands, aircraft, and three sides */
{key:'bridges',no:3,title:'Eight Bridges',place:'Twin Rivers',map:'delta',pos:[15,33],needs:['quiet'],credits:4500,start:[17,88],intel:['spike','helix'],
 text:'Four Crystal Spikes stand on four islands. Command wants to know what they are, and both of our enemies want us not to ask.',
 goals:['Capture all four Crystal Spikes','Hold them while Sami measures'],
 after:'All four Spikes are the same age, to the day. Sami\u2019s report was received, stamped and filed under \u201cinstrument error\u201d.',
 sides:[{fac:F_VAN,col:BLUE,corner:0,yard:1},{fac:F_SYN,col:RED,corner:1,ai:1,yard:1,max:22,name:'Iron Syndicate'},{fac:F_HEL,col:GREEN,corner:2,name:'Helix Collective'}],
 brief:[['sami','I got permission! Well. I got a signature. Commander, there are four Spikes at Twin Rivers, close enough together to measure all at once.'],
  ['brandt','What Keroua means is that whoever holds four Spikes holds the income of four Spikes. The Syndicate is already on the north-east island.'],
  ['brandt','You will have aircraft for this. The bridges are the only way across for everyone else. And if you meet the Helix, do not talk to them. They are very good at it.']],
 setup(m){allowKit(m,KIT3);
  m.build('power',0,11,97);m.build('power',0,5,95);m.build('refinery',0,13,95);m.build('barracks',0,10,91);m.build('guard',0,19,93);
  m.squad('rifle*2 rocket gren tank*2 eng',0,18,87,{face:-1});
  m.sp=[[14,82],[14,28],[96,82],[96,28]].map(([x,y])=>nearestCap(m,'spike',x,y));
  m.hx=[];for(const [x,y,f] of [[14,28,1.2],[96,82,-2.4]]){m.build('power',2,x-5,y-4);m.build('power',2,x+4,y-5);m.build('guard',2,x+4,y+1);m.build('turret',2,x-3,y+3);if(x<50)m.build('barracks',2,x+6,y-2);
   m.hx.push(...m.squad('rifle*'+m.n(2)+' rocket*'+m.n(1)+' tank',2,x+3,y+4,{face:f}))}
  m.cache('spike',31,34,'Instruments');m.cache('helix',70,76,'Helix node')},
 *script(m){
  yield 1.5;m.obj('four','Capture all four Crystal Spikes (0 of 4)');for(let i=0;i<4;i++)m.go(spikeMark(m,i));
  m.obj('radars','Capture both Radar Towers',{bonus:true,at:()=>blds.find(b=>b.type==='radar'&&b.side!==0)});m.obj('sref','Destroy a Syndicate Refinery',{bonus:true});
  m.go(function*(){yield ()=>blds.filter(b=>b.type==='radar').every(b=>b.side===0);m.done('radars');m.radio('brandt','Both Towers. Now I can see their whole island, and so can you.');m.scout(95,18,16)}());
  m.go(function*(){let n=0;yield ()=>{const c=m.count(1,'refinery');if(c<n)return true;n=c;return false};m.done('sref');m.radio('brandt','One Refinery less. They will feel that by nightfall.');m.pay(1200)}());
  m.radio('sami','The first one is just north of the base. Send a Field Engineer up. An Airfield would not hurt either, those islands are a long walk.');
  m.go(function*(){yield ()=>m.count(0,'airfield')>0;m.reinforce('gunship*2',3,80,[16,86]);m.radio('brandt','Two Kestrels, on loan. They fly over rivers. Do use that.')}());
  m.go(function*(){yield ()=>m.hx.some(h=>!h.dead&&units.some(u=>!u.dead&&u.side===0&&Math.hypot(u.x-h.x,u.y-h.y)<T*11));
   yield m.talk(['lund','You are the one from the valley. You saw the two roofs. I am called the Archivist, and I am sorry about this.'],['lund','We do not guard the Spikes from you. We guard them from being shot at. Everything that happens here is kept, Commander. Everything.'],['brandt','I said, do not talk to them.'])}());
  const held=()=>m.sp.filter(b=>b.side===0).length;let was=0,said=0;
  m.go(function*(){for(;;){const h=held();if(h!==was){was=h;if(m.find('four').st==='open')m.text('four',`Capture all four Crystal Spikes (${h} of 4)`)}
   if(h>said){said=h;if(h===2)m.radio('sami','Two. Same height as the first, to the millimetre. That is a very good builder or a very bad ruler.');if(h===3)m.radio('sami','Three. Same height, same age. Commander, I mean the same day.')}yield 1}}());
  yield ()=>held()===4;m.done('four');m.timer(120,'Measuring');m.obj('hold','Hold all four Spikes until the measurement is finished',{at:()=>m.sp.find(b=>b.side!==0)});
  yield m.talk(['sami','That is all four. I need two minutes, and I need nobody to touch anything.'],['kadlec','Foreman here. Those drill sites are ours, Commander. We paid for them. Everybody up, both bridges, now!']);
  m.go(function*(){for(let i=0;i<7&&!m.isDone('hold');i++){const L=m.attack(`rifle*${m.n(3)} rocket*${m.n(1)} tank*${m.n(1)}`,1,i%2?90:97,i%2?20:22,i%2?[37,62]:[95,30]),e=m.squad('eng',1,95,22)[0],b=m.sp[i%2?3:2];if(b.side===0)m.capture(e,b);yield Math.round(42/Math.sqrt(m.k))}}());
  m.radio('brandt','I heard that. Everything I can spare is on the western road to you. Put it in front of the Spikes.');m.reinforce('tank*3 rifle*2 rocket*2',3,70,[18,80]);m.pay(1500);
  let left=120,warn=0;for(;left>0;){yield .5;if(held()===4)left-=.5;else if(time>warn){warn=time+20;msg('A Spike was lost: the measurement has stopped','bad')}m.timer(left,held()===4?'Measuring':'Interrupted')}
  m.timer(null);m.done('hold');
  yield m.talk(['sami','Done. All four are the same age. Not the same year. The same hour.'],['sami','And I know the shape. It is a drill head, Marshal. Deep bore, the kind they used at Crater Rim. Four of them, sixty metres tall, and nobody made them.'],['brandt','Then your instruments are faulty. Come home.']);m.win()}},
/* ================================================================== 4: the white army */
{key:'white',no:4,title:'White on White',place:'Frostline',map:'frost',wx:'storm',pos:[33,17],needs:['roads','bridges'],credits:5000,start:[17,90],intel:['post','gate'],
 text:'Post Nine has stopped answering in the storm. Go and find out why.',
 goals:['Find out what happened at Post Nine'],
 after:'The gate at Frostline closed at 0600. You are recorded as lost. Act 2 follows: \u201cThe wrong side of the gate\u201d.',
 sides:[{fac:F_VAN,col:BLUE,corner:0,yard:1,team:1},{fac:F_VAN,col:WHITE,corner:1,team:2,name:'Unknown'},{fac:F_SYN,col:RED,corner:2,team:1,name:'Unknown'}],
 brief:[['brandt','Commander. The weather has closed in at Frostline and Post Nine has stopped answering. I expect a frozen antenna. Go and be bored for me.'],
  ['sami','Post Nine is answering, Marshal. I have them now. They are reading out our unit numbers.'],
  ['brandt','Whose unit numbers?'],['sami','Ours. Today\u2019s. They just said my name.']],
 setup(m){allowKit(m,KIT4);
  m.build('power',0,11,97);m.build('power',0,5,95);m.build('power',0,10,103);m.build('refinery',0,14,95);m.build('barracks',0,10,91);m.build('factory',0,5,89);m.build('tech',0,14,104);m.build('guard',0,20,94);m.build('turret',0,19,90);m.build('turret',0,14,86);
  m.first='rifle*2 rocket tank*2';m.team=m.squad(m.first,0,19,88,{face:-.6});m.sami=m.hero(m.squad('eng',0,17,89)[0],'Sami');m.sami.hp=m.sami.mhp=420;
  m.build('barracks',0,50,90);m.build('guard',0,54,87);m.build('guard',0,49,96);m.cache('post',51,95,'Log');m.cache('gate',28,45,'Sealed order')},
 *script(m){
  m.go(function*(){yield ()=>m.sami.dead;m.lose('Sami Keroua was killed.')}());
  const yardUp=()=>m.count(0,'yard')>0;let must=true;m.go(function*(){yield ()=>!yardUp()||!must;if(must)m.lose('The base at Frostline has fallen.')}());
  yield 1.5;m.obj('nine','Reach Post Nine',{at:[52,92]});m.obj('bring','Bring at least eight units out alive',{bonus:true,});
  yield m.talk(['sami','Forty tiles east, along the southern edge. I can still hear them. They have stopped reading numbers. Now they are breathing.']);
  yield ()=>m.near(0,52,92,8).length>0;m.done('nine');
  yield m.talk(['sami','The lights are on. The stove is warm. There is nobody here, and there is no blood.'],['sami','Movement to the north. They are ours, Commander! Vanguard tanks, Vanguard troopers. They are... why are they white?']);
  /* the first meeting: exactly the squad the player set out with */
  m.look(58,80);m.attack(m.first,1,62,70,[52,90]);yield 5;yield m.talk(['echo','Commander {name}. Go and be bored for me. Commander {name}. Go and be bored for me.']);
  m.obj('back','Fall back to the base',{at:[16,92]});yield m.talk(['brandt','That is not possible. Fall back to your base and hold it. A relief column will be with you in ten minutes.']);
  m.timer(600,'Relief column');m.go(mirror(m));
  yield ()=>m.near(0,15,92,13,'rifle rocket gren sniper tank htank mlrs buggy arty eng').length>=1&&m.near(0,15,92,16).includes(m.sami)||m.clock.t<540;m.done('back');
  m.obj('hold','Hold the base until the relief column arrives');
  yield ()=>m.clock.t<470;yield m.talk(['sami','Look at how they come in. Armour left, rockets behind, one squad wide on the right. That is you. That is how you did it at the river.']);
  yield ()=>m.clock.t<370;yield m.talk(['sami','They field what we field. You build a tank, and the next wave has a tank. It is not copying the Vanguard, Commander. It is copying you.']);
  yield ()=>m.clock.t<270;m.timer(null);m.radio('sami','Marshal, where is the column? I can see the road, and the road is empty.');
  yield m.talk(['brandt','There is no column. The line closes at Frostline at 0600. I am sorry, Commander. I have done this before, and it does not get easier.'],['sami','She is shutting the gate. She is shutting it with us outside.']);
  m.fail('hold');must=false;m.scout(10,14,9);m.look(12,16);const K=m.squad('stank*2 rifle*2 rocket',2,12,14,{face:1.2});for(const u of K)u.hold=true;
  yield m.talk(['kadlec','Commander, this is the Foreman. I know that tone of voice. I was at the last gate she closed.'],['kadlec','There is a gap in the rocks to the north-west, and some of my people are standing in it with a lamp. Walk towards the light. Do not stop to pack.']);
  m.obj('run','Get Sami to the light in the north-west',{at:[12,15]});m.timer(300,'The gap closes');m.push=true;
  yield ()=>{const p=m.p(12,15);if(!m.sami.dead&&Math.hypot(m.sami.x-p.x,m.sami.y-p.y)<T*5)return true;if(m.clock.t<=0){m.lose('The gap closed before you reached it.');return true}return false};
  if(m.over)return;const n=m.near(0,12,15,22).length;m.timer(null);m.done('run');if(n>=8)m.done('bring');else m.fail('bring');m.push=false;m.stop=true;
  yield m.talk(['sami','Commander. The white column has stopped at the edge of the light. They are just standing there.'],['echo','Walk towards the light. Do not stop to pack.'],['kadlec','Do not answer it. Come inside.']);m.win()}}
];

/* ---------- pieces the missions share ---------- */
function nearestCap(m,type,x,y){const p=m.p(x,y);return blds.filter(b=>b.type===type).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0]}
function* whenCap(m,type,x,y,id,then){const b=nearestCap(m,type,x,y);yield ()=>b.side===0;m.done(id);if(then)then()}
/* small raids on the first base until the camp's Barracks and War Factory are gone */
function* waves1(m){yield 45;for(let i=0;m.count(1,'barracks factory')>0;i++){const L=['rifle*1 buggy','rifle*2','rifle*2 rocket','rifle*2 tank','rifle*2 rocket tank'];m.attack(L[Math.min(i,m.k<1?2:L.length-1)],1,92,95,[14,93]);yield Math.round(110/Math.sqrt(m.k))}}
/* every Spike that is not the player's carries a mark */
function* spikeMark(m,i){const b=m.sp[i],k={at:[b.tx+.5,b.ty+.5],label:'Spike',col:'#ffd27a'};for(;;){const on=b.side!==0;if(on&&!m.marks.includes(k))m.marks.push(k);if(!on)m.marks=m.marks.filter(q=>q!==k);yield 1}}
/* the Echo: every wave is made of what the player's army is made of at that moment */
function echoOf(m,n){const c={};let all=0;for(const u of units)if(u.side===0&&!u.dead&&!u.air&&UDEF[u.type].dmg){c[u.type]=(c[u.type]||0)+1;all++}
  if(!all)return 'rifle*'+Math.max(1,Math.round(n/2));let L=[],sum=0;for(const t in c){const q=Math.max(1,Math.round(c[t]/all*n));L.push([t,q]);sum+=q}return L.map(([t,q])=>t+'*'+q).join(' ')}
function* mirror(m){const from=[[104,96],[60,60],[106,60],[62,98]];yield 55;
  for(let i=0;!m.stop;i++){const n=Math.min(22,Math.round((4+i*1.5)*m.k)),[x,y]=from[i%4];m.attack(echoOf(m,n),1,x,y,m.push?[14,50]:[16,90]);
    /* while the player runs, some of them try to get ahead */
    if(m.push)m.attack(echoOf(m,Math.max(2,Math.round(4*m.k))),1,60,30,[13,34]);yield m.push?32:Math.max(34,58-i*2)}}
