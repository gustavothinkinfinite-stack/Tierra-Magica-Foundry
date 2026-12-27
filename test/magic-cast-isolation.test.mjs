import assert from "node:assert/strict";
import test from "node:test";

globalThis.Actor = class {};
globalThis.game = { user: { targets: new Set() } };
globalThis.ui = { notifications: { warn: () => null, info() {} } };
globalThis.foundry = { utils: { escapeHTML: String }, applications: { api: { DialogV2: { confirm: async () => null } } } };
globalThis.ChatMessage = { getSpeaker: () => ({}), create: async () => ({}) };

const { TierraMagicaActor } = await import("../scripts/documents/actor.mjs");
const { installMagicGuards, spellNeedsCheck } = await import("../scripts/rules/magic-guards.mjs");
const { installSpellOutcomeGuards } = await import("../scripts/rules/spell-outcome-guards.mjs");
installMagicGuards(TierraMagicaActor);
installSpellOutcomeGuards(TierraMagicaActor);

function deferred() {
  let resolve;
  const promise = new Promise(r => { resolve = r; });
  return { promise, resolve };
}
function actor({ mana = 10, fatigue = 0, total = 3, beforeUpdate = async () => {} } = {}) {
  const a = new TierraMagicaActor();
  a.id = "test-actor"; a.name = "Actor de prueba";
  a.system = { skills: { channeling: { rank: 3 } }, resources: { mana: { value: mana } }, magic: {}, status: { fatigue } };
  a.items = [];
  a.items.get = id => a.items.find(item => item.id === id);
  a.rolls = [];
  a.rollCheck = async options => { a.rolls.push(options.label); return { total, rolls: [{ total }] }; };
  a.update = async changes => {
    await beforeUpdate(changes);
    for (const [key, value] of Object.entries(changes)) {
      const parts = key.split(".");
      let obj = a;
      for (const part of parts.slice(0,-1)) obj = obj[part];
      obj[parts.at(-1)] = value;
    }
  };
  return a;
}
function spell(id, checkMode, extra = {}) {
  return { id, type: "spell", name: id, system: {
    slug: id, grade: "basic", discipline: "influence", manaCost: 1,
    checkMode, targetMode: "self", difficulty: 12, requirements: [], ...extra
  } };
}

test("una tirada obligatoria concurrente no hereda el éxito de un lanzamiento automático sostenido", async () => {
  const entered = deferred(), resume = deferred();
  const a = actor({ beforeUpdate: async changes => {
    if (Object.hasOwn(changes, "system.magic.sustainedSpellIds")) {
      entered.resolve();
      await resume.promise;
    }
  }});
  const automatic = spell("automatico", "automatic", { sustained: true });
  a.items.push(automatic);
  const originalRoll = a.rollCheck;
  const first = a.useSpell(automatic);
  await entered.promise;
  try {
    const second = await a.useSpell(spell("obligatorio", "required"), { tmAutomaticResolution: true });
    assert.equal(second.tmAutomaticSpell, undefined);
    assert.equal(second.total, 3);
    assert.deepEqual(a.rolls, ["Hechizo: obligatorio · Influencia"]);
    assert.equal(a.rollCheck, originalRoll);
  } finally { resume.resolve(); }
  assert.equal((await first).tmAutomaticSpell, true);
  assert.equal(a.system.resources.mana.value, 8);
  assert.deepEqual(a.system.magic.sustainedSpellIds, ["automatico"]);
  assert.equal(a.rollCheck, originalRoll);
});

test("Sobrecarga exitosa conserva su tirada y el coste aunque el lanzamiento final sea automático", async () => {
  const a = actor({ mana: 1, total: 17 });
  const result = await a.useSpell(spell("sobre", "automatic", { manaCost: 2 }));
  assert.equal(result.tmAutomaticSpell, true);
  assert.deepEqual(a.rolls, ["Sobrecarga: sobre"]);
  assert.equal(a.system.resources.mana.value, 0);
  assert.equal(a.system.status.fatigue, 2);
});

test("Sobrecarga fallida aborta el hechizo automático", async () => {
  const a = actor({ mana: 1, total: 3 });
  const result = await a.useSpell(spell("sobre-fallo", "automatic", { manaCost: 2 }));
  assert.equal(result.tmSpellAborted, true);
  assert.notEqual(result.tmAutomaticSpell, true);
  assert.deepEqual(a.rolls, ["Sobrecarga: sobre-fallo"]);
  assert.equal(a.system.resources.mana.value, 0);
  assert.equal(a.system.status.fatigue, 2);
});

test("sin Maná suficiente no se produce éxito gratuito", async () => {
  const a = actor({ mana: 0 });
  const result = await a.useSpell(spell("sin-mana","automatic"));
  assert.equal(result, null);
  assert.equal(a.system.resources.mana.value, 0);
  assert.deepEqual(a.rolls, []);
});

test("cancelar decisión contextual no tira ni consume Maná", async () => {
  const a = actor();
  foundry.applications.api.DialogV2.confirm = async () => null;
  assert.equal(await a.useSpell(spell("cancelado","contextual")), null);
  assert.equal(a.system.resources.mana.value, 10);
  assert.deepEqual(a.rolls, []);
});

test("la decisión contextual afirmativa exige tirada aunque la opción del llamador solicite omitirla", async () => {
  const a = actor();
  foundry.applications.api.DialogV2.confirm = async () => true;
  const result=await a.useSpell(spell("contextual","contextual"), { tmAutomaticResolution:true });
  assert.equal(result.total,3);
  assert.notEqual(result.tmAutomaticSpell,true);
  assert.equal(a.system.resources.mana.value,9);
  assert.deepEqual(a.rolls,["Hechizo: contextual · Influencia"]);
});

test("la decisión contextual negativa conserva resolución automática y pago", async () => {
  const a=actor();
  foundry.applications.api.DialogV2.confirm = async () => false;
  const result=await a.useSpell(spell("contextual","contextual"));
  assert.equal(result.tmAutomaticSpell,true);
  assert.equal(a.system.resources.mana.value,9);
  assert.deepEqual(a.rolls,[]);
});

test("la oposición requiere prueba incluso si la ficha declara checkMode automático", () => {
  for (const defense of ["normal","mental","body"]) assert.equal(spellNeedsCheck({system:{defense,checkMode:"automatic"}}),true);
});
