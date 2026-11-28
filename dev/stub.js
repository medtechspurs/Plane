function el(){return new Proxy({children:{length:0},classList:{toggle(){},add(){},remove(){}},style:{}},{get(o,k){if(k in o)return o[k];if(['addEventListener','appendChild','remove','removeChild','focus'].includes(k))return()=>{};if(k==='querySelector')return()=>null;return o[k]},set(o,k,v){o[k]=v;return true}})}
const els={};
global.document={getElementById:id=>els[id]||(els[id]=el()),createElement:()=>el(),addEventListener(){},hidden:false,activeElement:null};
global.window={};global.navigator={};global.requestAnimationFrame=()=>{};global.performance={now:()=>0};global.setTimeout=()=>0;global.clearTimeout=()=>{};
global.fetch=()=>Promise.reject(0);
require('./g.js');
window.__t.confirm(false);
module.exports=window.__t;
