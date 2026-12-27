import test from "node:test";
import assert from "node:assert/strict";
globalThis.Actor=class {};
globalThis.ui={notifications:{warn:()=>null,info:()=>null}};
globalThis.game={user:{isGM:true}};
globalThis.foundry={utils:{deepClone:structuredClone}};
const {TierraMagicaActor}=await import("../scripts/documents/actor.mjs");
const {installCurrencyRules}=await import("../scripts/rules/currency.mjs");
const {completionUpdates}=await import("../scripts/rules/creation.mjs");
const {buildAllCrea13Fixtures}=await import("./fixtures/crea-13-builds.mjs");
installCurrencyRules(TierraMagicaActor);
const starting=buildAllCrea13Fixtures()[0].actor;
function cost(amount,type="armor") {
  return {name:"Equipo de prueba",type,system:{slug:"test-gear",acquisition:{mode:"purchased",stage:"creation",paid:{resource:"pei",amount,known:true}}}};
}
function create({spent=0,copper=0,status="building",granted=false,updateHook=async()=>{}}={}) {
  const actor=new TierraMagicaActor();
  actor.type="character";
  actor.system=structuredClone(starting.system);
  actor.system.creation={status,initialReserveGranted:granted,revision:0,equipmentBudgetCopper:2000};
  actor.system.currency.totalCopper=copper;
  actor.items=structuredClone(starting.items.filter(item=>item.system.acquisition?.paid?.resource!=="pei"));
  if(spent)actor.items.push(cost(spent));
  actor.updates=[];
  actor.update=async changes=>{
    await updateHook(changes);
    actor.updates.push(changes);
    for(const [key,value] of Object.entries(changes)){
      const path=key.split(".");let target=actor;
      for(const part of path.slice(0,-1))target=target[part];
      target[path.at(-1)]=value;
    }
    return actor;
  };
  return actor;
}
for(const [spent,expected] of [[0,2000],[1600,400],[2000,0]]) {
  test(`cierre real Actor: gasto ${spent} deja ${expected}`,async()=>{
    const a=create({spent});
    assert.equal(await a.completeCreation(),a);
    assert.equal(a.system.currency.totalCopper,expected);
    assert.equal(a.system.creation.initialReserveGranted,true);
    assert.equal(a.system.creation.status,"complete");
    assert.equal(a.system.creation.equipmentBudgetCopper,0);
    assert.equal(await a.completeCreation(),null);
    assert.equal(a.updates.length,1);
  });
}
test("exceso no modifica actor ni concede saldo",async()=>{
  const a=create({spent:2001});
  assert.equal(completionUpdates(a),null);
  await a.completeCreation();
  assert.equal(a.updates.length,0);
  assert.equal(a.system.currency.totalCopper,0);
  assert.equal(a.system.creation.status,"building");
});
test("moneda preexistente se conserva sin segundo subsidio",async()=>{
  const a=create({spent:1600,copper:55});
  await a.completeCreation();
  assert.equal(a.system.currency.totalCopper,455);
  await a.beginRebuild();
  a.items=a.items.filter(i=>i.type!=="armor");
  await a.completeCreation();
  assert.equal(a.system.currency.totalCopper,455);
});
test("actor histórico, incluso sin marcador, no recibe oro por reconstruir",async()=>{
  const a=create({status:"complete",copper:137});
  assert.equal(await a.completeCreation(),null);
  assert.equal(a.updates.length,0);
  await a.beginRebuild();
  await a.completeCreation();
  assert.equal(a.system.currency.totalCopper,137);
});
test("creación marcada no concede dinero adicional",async()=>{
  const a=create({granted:true,copper:200,spent:1600});
  await a.completeCreation();
  assert.equal(a.system.currency.totalCopper,200);
});
test("doble click concurrente se liquida una sola vez",async()=>{
  let release;const wait=new Promise(r=>release=r);
  const a=create({updateHook:()=>wait});
  const first=a.completeCreation();
  assert.equal(await a.completeCreation(),null);
  assert.equal(await a.beginRebuild(),null);
  assert.equal(await a.acquireItem(cost(100)),null);
  release();
  await first;
  assert.equal(a.system.currency.totalCopper,2000);
  assert.equal(a.updates.length,1);
});
test("fallo de persistencia suelta bloqueo y permite reintentar",async()=>{
  let fail=true;
  const a=create({updateHook:async()=>{if(fail){fail=false;throw Error("fallo simulado");}}});
  await assert.rejects(a.completeCreation(),/fallo simulado/);
  assert.equal(a.system.currency.totalCopper,0);
  await a.completeCreation();
  assert.equal(a.system.currency.totalCopper,2000);
});
test("métodos legados no acuñan, descartan ni descuentan dinero por vía alternativa",async()=>{
  const a=create({spent:1600});
  await a.grantInitialReserve();
  await a.closeCreationEquipment();
  await a.spendCreationPei(100);
  assert.equal(a.updates.length,0);
  await a.completeCreation();
  assert.equal(a.system.currency.totalCopper,400);
});
test("coste fraccionario y saldo inválido se rechazan",()=>{
  assert.equal(completionUpdates(create({spent:90.1})),null);
  assert.equal(completionUpdates(create({copper:-1})),null);
});
test("cierre no se adelanta a una compra en curso; se liquida contra el Item efectivo",async()=>{
  const a=create();
  let entered,release;const started=new Promise(r=>entered=r),wait=new Promise(r=>release=r);
  a.createEmbeddedDocuments=async(_type,items)=>{
    entered();await wait;
    a.items.push(...items);
    return items;
  };
  const armor={name:"Coraza de prueba",type:"armor",system:{slug:"coraza-de-prueba",priceCopper:1600,priceStatus:"exact",requirements:[],rules:[]}};
  const purchasing=a.acquireItem(armor);
  await started;
  assert.equal(await a.completeCreation(),null);
  release();
  assert.ok(await purchasing);
  assert.equal(await a.completeCreation(),a);
  assert.equal(a.system.currency.totalCopper,400);
  assert.equal(a.items.filter(i=>i.system.slug==="coraza-de-prueba").length,1);
});
test("compra superior al presupuesto no crea Item ni debita saldo",async()=>{
  const a=create();
  a.createEmbeddedDocuments=async()=>{throw Error("no debe crear");};
  const armor={name:"Coraza excesiva",type:"armor",system:{slug:"coraza-excesiva",priceCopper:2001,priceStatus:"exact",requirements:[],rules:[]}};
  assert.equal(await a.acquireItem(armor),null);
  assert.equal(a.updates.length,0);
  await a.completeCreation();
  assert.equal(a.system.currency.totalCopper,2000);
});
