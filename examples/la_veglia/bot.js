const VM=require('scratch-vm'),fs=require('fs');
const vm=new VM();const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
await vm.loadProject(fs.readFileSync('La_Veglia.sb3'));
const rt=vm.runtime;
const miss=new Set();for(const t of rt.targets)for(const b of Object.values(t.blocks._blocks)){const o=b.opcode;if(!rt.getOpcodeFunction(o)&&!rt.getIsHat(o)&&!b.shadow&&!/^(procedures|data_variable|argument)/.test(o))miss.add(o)}
console.log('opcode mancanti:',[...miss]);
const st=rt.getTargetForStage();const v=n=>Object.values(st.variables).find(a=>a.name===n);
const g=n=>v(n).value,set=(n,x)=>v(n).value=x;
rt.currentStepTime=1000/30;vm.greenFlag();
const step=async n=>{for(let i=0;i<n;i++){rt._step();await sleep(33)}};
const mouse=(x,y,d)=>vm.postIOData('mouse',{x:x+240,y:180-y,canvasWidth:480,canvasHeight:360,isDown:d});
const click=async(x,y)=>{mouse(x,y,false);await step(2);mouse(x,y,true);await step(3);mouse(x,y,false);await step(3)};
const bg=()=>st.getCostumes()[st.currentCostume].name;
await step(5);
for(let i=0;i<3;i++){console.log('pagina',g('testo'),bg());await click(0,0)}
await step(5);console.log('gioco',g('gioco'),'bg',bg());
await click(215,-150);console.log('destra: vista',g('vista'),bg());await click(-215,-150);await click(-215,-150);console.log('sinistra x2: vista',g('vista'),bg());
set('porta',2.2);await step(3);console.log('porta',bg());await click(0,0);console.log('chiusa',g('porta'),bg());
// morte
set('porta',4.1);await step(60);console.log('esito',g('esito'),'testo',g('testo'));await click(0,0);await step(5);console.log('riavvio gioco',g('gioco'),g('testo'),g('ora'));
// candela
set('candela',40);await click(-200,-10);console.log('candela',Math.round(g('candela')),'fiamm',g('fiammiferi'));
// notte intera
const seen=[];let n=0;
while(g('esito')!=='alba'&&n++<60){
 if(g('testo')==='chiudi'){mouse(30,30,true);await step(170);console.log('evento occhi ->',g('evento'),g('esito')||'vivo');mouse(30,30,false);await step(3);continue}
 if(g('testo')){seen.push(g('testo'));await click(0,0);continue}
 set('corpo',0);set('porta',0);set('specchio',0);set('candela',100);
 if(g('tempo')>18||![2,4].includes(g('ora')))set('tempo',39.9); else set('tempo',15.9);
 await step(4)}
console.log(seen.join(),'esito',g('esito'),'ora',g('ora'));
await step(220);console.log('finale',g('testo'),bg());
process.exit(0)})();
