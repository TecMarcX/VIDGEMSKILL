import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {lupaEnCanvas,marcoLente} from "../assets/animar.mjs";

const texto=readFileSync(new URL("../assets/LECTURA.txt",import.meta.url),"utf8");
const code=texto.match(/^```ts\n\/\/ CANDADO DE CÓDIGO[^\n]*\n([\s\S]*?)^```$/m)[1];
const boca=new Function("activeAudioTurn","character","smoothedRmsBySpeaker","frame",code+"\nreturn mouthOpen;");
const persona={id:"uno",genderStyle:"a"};
const turno={speakerId:"uno",voiceGender:"a"};
const prueba=(modo,datos={uno:[.42]})=>boca({...turno,deliveryMode:modo},persona,datos,0);
assert.equal(boca(null,persona,{},0),0);
for(const modo of [undefined,"","offscreen_voiceover","otro"])assert.equal(prueba(modo),0);
for(const modo of ["onscreen_presenter","character_dialogue"]){
  assert.equal(prueba(modo),.42);
  for(const valor of [undefined,NaN,-1,Infinity])assert.throws(()=>prueba(modo,{uno:[valor]}));
  assert.throws(()=>boca({...turno,deliveryMode:modo,voiceGender:"b"},persona,{uno:[.1]},0));
}
let orden=[];
const soporte={width:300,height:300},ctx={
 canvas:{...soporte},save(){},restore(){},setTransform(){},beginPath(){},arc(){},clip(){},stroke(){},
 fillRect(){orden.push(this.fillStyle)},drawImage(){orden.push("pintado")}
};
const caja=[120,130,180,155], lente=marcoLente(caja,[0,0,300,300],2,6);
const voz={literal:"goma",id:"goma1",frame:15}, registro={...voz,caja};
const usar=m=>lupaEnCanvas(ctx,soporte,{...lente,...m},voz,registro);
usar({fondo:"#123abc"});
assert.deepEqual(orden,["#123abc","pintado"]);
for(const fallo of [{fondo:"#123abc00"},{fondo:"transparent"},{radio:5},{centro:[98,120]},{aumento:1}]){
   assert.throws(()=>usar(fallo));
}
console.log("RMS, identidad, lectura completa y fondo opaco verificados");
