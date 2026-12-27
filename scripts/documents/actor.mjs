import { weaponImpactChat, weaponMissChat } from "../rules/combat-chat.mjs";
import { TM_CONFIG } from "../config.mjs";
import {
  toNumber, clamp, rankBonus, rollFormula,
  classifyResult, extraordinaryTag, finalDamage
} from "../rules.mjs";
import { attackHits, resolveWeaponImpact } from "../rules/combat-impact.mjs";
import { pendingDamageRequest } from "../rules/damage-delivery.mjs";
import { damageTypeLabel, mergeDamageTraits } from "../rules/damage-types.mjs";
import {
  minimumSpellRank, skillRankCost, skillsPdCost,
  spellOperationalSkill, validateSkillProgression
} from "../rules/skills.mjs";
import { prepareRuleElements, modifiersForSelector } from "../rules/rule-elements.mjs";
import { deriveActorState } from "../rules/derived-state.mjs";
import { resolveActorDefense } from "../rules/defense-context.mjs";
import { resourceMaximum } from "../rules/resource-reconciliation.mjs";
import { withActorResourceLock } from "../rules/resource-mutation.mjs";
import { boundedHealthRecoveryUpdates, healingCap } from "../rules/healing-delivery.mjs";
import {
  planDeviceChargeInterval,
  planDeviceEnergyConsumption,
  resolveDeviceEnergySupply,
  withDeviceEnergyLock
} from "../rules/device-energy.mjs";
import {
  applyHealthDamageAuthoritatively,
  chargeDeviceEnergyAuthoritatively,
  consumeDeviceEnergyAuthoritatively
} from "../rules/state-authority.mjs";
import { deriveDevelopmentBudget, validateCreationState, completionUpdates, INITIAL_ATTRIBUTE_BASE, INITIAL_ATTRIBUTE_INCREASES, INITIAL_ATTRIBUTE_MAX, ORDINARY_ATTRIBUTE_MAX, nextAttributeUpgradeCost, canAffordDevelopmentPd } from "../rules/creation.mjs";
import { evaluateRequirements } from "../rules/requirements.mjs";
import { contentIdentityKey, duplicateIdentity, normalizeSlug } from "../rules/identity.mjs";
import { preflightAcquisition, preflightPhysicalPurchase, isPhysicalPurchaseType } from "../rules/acquisition.mjs";

function resolvedRollTotal(message) {
  return toNumber(message?.rolls?.[0]?.total ?? message?.roll?.total ?? message?.total, Number.NaN);
}

export class TierraMagicaActor extends Actor {
  prepareDerivedData() {
    super.prepareDerivedData();
    const s = this.system;
    const a = s.attributes ?? {};
    const rulePreparation = prepareRuleElements([...this.items], { skillDefinitions: TM_CONFIG.skills });
    this._tmRulePreparation = rulePreparation;

    // La Ascendencia es la autoridad del paquete racial: aplica Escala y Movimiento
    // derivados sin exigir que el jugador copie manualmente esos valores a la ficha.
    if (this.type === "character") {
      const ancestry = this.items.find((item) => item.type === "ancestry") ?? null;
      const ancestryScale = String(ancestry?.system?.choices?.scale || ancestry?.system?.scale || "");
      if (ancestryScale && TM_CONFIG.sizes[ancestryScale]) {
        s.traits ??= {};
        s.traits.size = ancestryScale;
      }
      const ancestryMovement = Number(ancestry?.system?.movementBase);
      if (Number.isFinite(ancestryMovement) && ancestryMovement > 0) {
        s.movement ??= {};
        s.movement.base = ancestryMovement;
      }
    }

    for (const attribute of Object.values(a)) {
      const base = clamp(attribute.baseValue ?? attribute.value, 0, 99);
      attribute.baseValue = base;
      attribute.creationValue = clamp(attribute.creationValue ?? base, 0, 99);
      // Compatibilidad hasta CREA-12: value refleja el valor base antes de derivados.
      attribute.value = base;
    }

    const vig = toNumber(a.vig?.value, 1);
    const agi = toNumber(a.agi?.value, 1);
    const vol = toNumber(a.vol?.value, 1);

    for (const [key, skill] of Object.entries(s.skills ?? {})) {
      skill.rank = clamp(Math.floor(toNumber(skill.rank)), 0, 5);
      skill.baseRank = skill.rank;
      skill.grantedRank = clamp(Math.floor(toNumber(rulePreparation.skillRankUpgrades?.[key])), 0, 5);
      skill.effectiveRank = Math.max(skill.baseRank, skill.grantedRank);
      skill.rankBonus = rankBonus(skill.effectiveRank, TM_CONFIG.rankBonuses);
      skill.temporary = toNumber(skill.temporary);
      skill.other = toNumber(skill.other);
      skill.label = TM_CONFIG.skills[key]?.label ?? key;
      skill.rankLabel = TM_CONFIG.rankLabels[skill.effectiveRank] ?? "";
      skill.pdCost = skillRankCost(skill.baseRank);
      skill.breakdown = this._buildSkillBreakdown(key, skill, rulePreparation);
      skill.bonus = skill.breakdown.total;
    }

    if (this.type === "character") {
      const martialKeys = ["lightWeapons","martialWeapons","heavyWeapons","rangedWeapons"];
      const highestMartialRank = martialKeys.reduce(
        (highest, key) => Math.max(highest, toNumber(s.skills?.[key]?.effectiveRank ?? s.skills?.[key]?.rank, 0)),
        0
      );
      s.combat ??= {};
      s.combat.defensiveRank = Math.max(0, Math.min(5, Math.floor(highestMartialRank)));
    }

    const level = Math.max(1, Math.floor(toNumber(s.details?.level, 1)));
    const pdTotal = 25 + Math.max(0, level - 1) * 4;
    const specializations = this.items
      .filter((item) => item.type === "specialization" && item.system?.skill)
      .map((item) => ({ skill: item.system.skill, name: item.name }));
    const development = deriveDevelopmentBudget(this, { skillKeys: Object.keys(TM_CONFIG.skills) });
    const creationActive = this.system.creation?.status !== "complete";
    const skillValidation = validateSkillProgression({
      skills: s.skills,
      skillDefinitions: TM_CONFIG.skills,
      level,
      pdSpent: development.pdSpent,
      pdTotal,
      specializations,
      creationActive
    });

    const derivedState = deriveActorState({
      actorType: this.type,
      system: s,
      items: [...this.items],
      rulePreparation,
      defensiveRankBonuses: TM_CONFIG.defensiveRankBonuses
    });
    const damageTraits = mergeDamageTraits(s.damageTraits, rulePreparation.damageTraits);

    s.derived = {
      ...derivedState,
      skillsPdCost: skillValidation.cost,
      skillIssues: skillValidation.issues,
      skillsValid: skillValidation.valid,
      pdTotal: development.pdTotal,
      pdSpent: development.pdSpent,
      pdAvailable: development.pdAvailable,
      prTotal: development.prTotal,
      prSpent: development.prSpent,
      prAvailable: development.prAvailable,
      peiTotal: development.peiTotal,
      peiSpent: development.peiSpent,
      peiAvailable: development.peiAvailable,
      damageTraits,
      rollOptions: rulePreparation.rollOptions,
      ruleModifiers: rulePreparation.modifiers,
      ruleIssues: rulePreparation.issues
    };

    if (s.resources?.health) s.resources.health.max = s.derived.healthMax;
    if (s.resources?.mana) s.resources.mana.max = s.derived.manaMax;
  }

  async rollAttribute(key, options = {}) {
    return this.rollCheck({
      label: TM_CONFIG.attributes[key] ?? key,
      attributeKey: key,
      skillKey: null,
      ...options
    });
  }

  async rollSkill(key, options = {}) {
    const skill = this.system.skills?.[key];
    if (!skill) return null;
    const attributeKey = options.attributeKey ?? await this.#chooseAttribute(key);
    if (!attributeKey) return null;
    return this.rollCheck({
      label: TM_CONFIG.skills[key]?.label ?? key,
      attributeKey,
      skillKey: key,
      ...options
    });
  }

  async rollCheck({ label, attributeKey, skillKey = null, df = null, mode = "normal", modifier = 0, targetName = "" } = {}) {
    const attribute = toNumber(this.system.attributes?.[attributeKey]?.value);
    const skillData = skillKey ? this.system.skills?.[skillKey] : null;
    const skill = skillData ? toNumber(skillData.bonus) : 0;
    const totalModifier = attribute + skill + toNumber(modifier);
    const roll = await new Roll(rollFormula(mode, totalModifier), this.getRollData()).evaluate();

    let tag = "";
    let resultText = "";
    if (df !== null && df !== undefined && df !== "") {
      const result = classifyResult(roll.total, df);
      tag = extraordinaryTag(roll);
      resultText = "<p><strong>" + result.degree + "</strong> · DF " + toNumber(df) + " · margen " + result.margin + "</p>";
      if (tag === "Hazaña") resultText += result.success
        ? "<p class='tm-extraordinary'>Hazaña: éxito excepcional.</p>"
        : "<p class='tm-extraordinary'>Hazaña en fallo: surge una ventaja, descubrimiento u oportunidad coherente.</p>";
      if (tag === "Pifia") resultText += result.success
        ? "<p class='tm-extraordinary'>Pifia en éxito: el objetivo se logra con una complicación coherente.</p>"
        : "<p class='tm-extraordinary'>Pifia: fallo con una complicación seria y contextual.</p>";
    } else {
      tag = extraordinaryTag(roll);
      if (tag) resultText = "<p class='tm-extraordinary'><strong>" + tag + "</strong></p>";
    }

    const skillBreakdown = skillKey ? this.#skillBreakdownHtml(skillKey, attribute, modifier) : "";
    const flavor = "<div class='tm-chat-card'><strong>" + foundry.utils.escapeHTML(label) + " · " +
      foundry.utils.escapeHTML(this.name) + "</strong><p>" +
      foundry.utils.escapeHTML(TM_CONFIG.attributes[attributeKey] ?? attributeKey) +
      (skillKey ? " + " + foundry.utils.escapeHTML(TM_CONFIG.skills[skillKey]?.label ?? skillKey) : "") +
      " · " + (mode === "advantage" ? "Ventaja" : mode === "disadvantage" ? "Desventaja" : "Normal") +
      "</p>" + (targetName ? "<p>Objetivo: <strong>"+foundry.utils.escapeHTML(targetName)+"</strong>.</p>" : "") + skillBreakdown + resultText + "</div>";

    return roll.toMessage({
      speaker: ChatMessage.getSpeaker({ actor: this }),
      flavor,
      rollMode: game.settings.get("core", "rollMode")
    });
  }

  async configureAndRollSkill(key) {
    const skill = this.system.skills?.[key];
    if (!skill) return null;
    const suggestedAttribute = TM_CONFIG.skills[key]?.suggestedAttribute ?? "int";
    const options = Object.entries(TM_CONFIG.attributes)
      .map(([k, v]) => "<option value='" + k + "'" + (k === suggestedAttribute ? " selected" : "") + ">" + v + "</option>").join("");
    const breakdown = skill.breakdown ?? this._buildSkillBreakdown(key, skill);
    const result = await Dialog.prompt({
      title: "Tirada de " + (TM_CONFIG.skills[key]?.label ?? key),
      content:
        this.#skillDialogSummary(breakdown) +
        "<div class='form-group'><label>Atributo</label><select name='attribute'>" + options + "</select></div>" +
        "<div class='form-group'><label>Modo</label><select name='mode'><option value='normal'>Normal</option><option value='advantage'>Ventaja</option><option value='disadvantage'>Desventaja</option></select></div>" +
        "<div class='form-group'><label>DF</label><input name='df' type='number' placeholder='Sin DF'/></div>" +
        "<div class='form-group'><label>Modificador de tirada</label><input name='modifier' type='number' value='0'/></div>",
      label: "Tirar",
      callback: (html) => ({
        attributeKey: html.find("[name='attribute']").val(),
        mode: html.find("[name='mode']").val(),
        df: html.find("[name='df']").val(),
        modifier: html.find("[name='modifier']").val()
      }),
      rejectClose: false
    });
    if (!result) return null;
    return this.rollSkill(key, result);
  }

  async rollInitiativeCheck() {
    const modifier = toNumber(this.system.derived?.initiativeModifier, toNumber(this.system.attributes?.per?.value, 1));
    const roll = await new Roll(rollFormula("normal", modifier), this.getRollData()).evaluate();
    return roll.toMessage({
      speaker: ChatMessage.getSpeaker({ actor: this }),
      flavor: "<div class='tm-chat-card'><strong>Iniciativa · " +
        foundry.utils.escapeHTML(this.name) + "</strong><p>2d10 + modificador preparado (" +
        this.#signed(modifier) + ")</p></div>",
      rollMode: game.settings.get("core", "rollMode")
    });
  }

  async setCreationAttribute(key, value) {
    if (this.type !== "character") return null;
    const creationStatus = this.system.creation?.status ?? "complete";
    if (!["building", "rebuilding"].includes(creationStatus)) {
      return ui.notifications.warn("Los aumentos gratuitos de Atributo sólo se editan durante creación o reconstrucción autorizada.");
    }
    const attributes = this.system.attributes ?? {};
    if (!Object.prototype.hasOwnProperty.call(attributes, key)) return null;
    const next = Math.floor(toNumber(value, INITIAL_ATTRIBUTE_BASE));
    if (next < INITIAL_ATTRIBUTE_BASE || next > INITIAL_ATTRIBUTE_MAX) {
      return ui.notifications.warn("Durante creación cada Atributo debe quedar entre 1 y 3.");
    }
    let increases = 0;
    for (const [attributeKey, attribute] of Object.entries(attributes)) {
      const current = attributeKey === key
        ? next
        : Math.floor(toNumber(attribute?.creationValue ?? attribute?.baseValue ?? attribute?.value, INITIAL_ATTRIBUTE_BASE));
      increases += Math.max(0, current - INITIAL_ATTRIBUTE_BASE);
    }
    if (increases > INITIAL_ATTRIBUTE_INCREASES) {
      return ui.notifications.warn("La creación dispone de exactamente 6 aumentos gratuitos de Atributo.");
    }
    const currentCreation = Math.floor(toNumber(attributes?.[key]?.creationValue ?? attributes?.[key]?.baseValue, INITIAL_ATTRIBUTE_BASE));
    const currentBase = Math.floor(toNumber(attributes?.[key]?.baseValue ?? currentCreation, currentCreation));
    const progressed = currentBase > currentCreation;
    const nextBase = creationStatus === "building" || !progressed ? next : Math.max(currentBase, next);
    return this.update({
      ["system.attributes." + key + ".creationValue"]: next,
      ["system.attributes." + key + ".baseValue"]: nextBase,
      "system.creation.revision": toNumber(this.system.creation?.revision) + 1
    });
  }

  async setSkillRank(key, requestedRank) {
    if (!TM_CONFIG.skills[key]) return ui.notifications.warn("Habilidad no canónica: " + key + ".");
    const rank = Math.max(0, Math.min(5, Math.floor(toNumber(requestedRank))));
    const current = Math.max(0, Math.min(5, Math.floor(toNumber(this.system.skills?.[key]?.rank))));

    if (this.type !== "character") {
      return this.update({ ["system.skills." + key + ".rank"]: rank });
    }
    if (rank < current && this.system.creation?.status === "complete") {
      return ui.notifications.warn("Reducir rangos requiere creación abierta o una reconstrucción autorizada.");
    }

    const candidate = {};
    for (const skillKey of Object.keys(TM_CONFIG.skills)) {
      candidate[skillKey] = { rank: skillKey === key ? rank : toNumber(this.system.skills?.[skillKey]?.rank) };
    }
    const level = Math.max(1, Math.floor(toNumber(this.system.details?.level, 1)));
    const pdTotal = 25 + Math.max(0, level - 1) * 4;
    const specializations = this.items
      .filter((item) => item.type === "specialization" && item.system?.skill)
      .map((item) => ({ skill: item.system.skill, name: item.name }));
    const validation = validateSkillProgression({
      skills: candidate,
      skillDefinitions: TM_CONFIG.skills,
      level,
      pdSpent: Math.max(toNumber(this.system.details?.pdSpent), skillsPdCost(candidate, Object.keys(TM_CONFIG.skills))),
      pdTotal,
      specializations,
      creationActive: this.system.creation?.status !== "complete"
    });
    const blocking = validation.issues.find((issue) =>
      ["rank-level", "level-one-expert-limit", "grand-master-specialization", "skills-over-budget",
        "specialization-parent-rank", "specialization-creation-limit", "specialization-duplicate"].includes(issue.code)
    );
    if (blocking) {
      const messages = {
        "rank-level": "El nivel actual no permite ese rango.",
        "level-one-expert-limit": "A nivel 1 sólo puede existir una Habilidad Experta.",
        "grand-master-specialization": "Gran Maestro requiere una Especialización coherente cuando la Habilidad posee catálogo.",
        "skills-over-budget": "Los rangos de Habilidad superarían los PD profesionales disponibles.",
        "specialization-parent-rank": "Una Especialización requiere su Habilidad madre Entrenada.",
        "specialization-creation-limit": "Durante creación hay un máximo de 2 Especializaciones por Habilidad madre.",
        "specialization-duplicate": "La misma Especialización no puede adquirirse dos veces."
      };
      return ui.notifications.warn(messages[blocking.code] ?? "El rango solicitado no es válido.");
    }

    const skillKeys = Object.keys(TM_CONFIG.skills);
    const currentSkillCost = skillsPdCost(this.system.skills ?? {}, skillKeys);
    const candidateSkillCost = skillsPdCost(candidate, skillKeys);
    const pdDelta = Math.max(0, candidateSkillCost - currentSkillCost);
    if (pdDelta > 0) {
      const affordability = canAffordDevelopmentPd(this, pdDelta, { skillKeys });
      if (!affordability.valid) {
        return ui.notifications.warn(
          "La mejora cuesta " + pdDelta + " PD, pero sólo hay " +
          Math.max(0, affordability.budget.pdAvailable) + " PD disponibles."
        );
      }
    }

    return this.update({ ["system.skills." + key + ".rank"]: rank });
  }

  async closeSkillBuild() {
    return ui.notifications.info("CREA-11 utiliza un cierre global de creación. Usa Completar creación cuando todas las elecciones estén listas.");
  }

  async advanceLevel() {
    if (this.type !== "character") return null;
    if ((this.system.creation?.status ?? "complete") !== "complete") {
      return ui.notifications.warn("La progresión de nivel sólo está disponible con la creación cerrada.");
    }
    const current = Math.max(1, Math.floor(toNumber(this.system.details?.level, 1)));
    if (current >= 20) return ui.notifications.warn("Nivel 20 es el máximo ordinario.");
    return this.update({ "system.details.level": current + 1 });
  }

  async upgradeAttribute(key) {
    if (this.type !== "character") return null;
    if ((this.system.creation?.status ?? "complete") !== "complete") {
      return ui.notifications.warn("Las mejoras de Atributo por PD sólo están disponibles después de cerrar creación.");
    }
    const attribute = this.system.attributes?.[key];
    if (!attribute) return ui.notifications.warn("Atributo no canónico: " + key + ".");

    const creationValue = Math.max(INITIAL_ATTRIBUTE_BASE, Math.floor(toNumber(attribute.creationValue, INITIAL_ATTRIBUTE_BASE)));
    const current = Math.floor(toNumber(attribute.baseValue ?? attribute.value, creationValue));
    if (current < creationValue) {
      return ui.notifications.warn("El valor base no puede quedar por debajo del valor fijado en creación.");
    }

    const cost = nextAttributeUpgradeCost(current);
    if (cost === null || current >= ORDINARY_ATTRIBUTE_MAX) {
      return ui.notifications.warn("La progresión ordinaria de Atributos termina en 5; valores 6+ requieren una fuente sobrenatural explícita.");
    }

    const skillKeys = Object.keys(TM_CONFIG.skills);
    const affordability = canAffordDevelopmentPd(this, cost, { skillKeys });
    if (!affordability.valid) {
      return ui.notifications.warn(
        "Mejorar " + (TM_CONFIG.attributes[key] ?? key) + " de " + current + " a " + (current + 1) +
        " cuesta " + cost + " PD, pero sólo hay " + Math.max(0, affordability.budget.pdAvailable) + " PD disponibles."
      );
    }

    return this.update({ ["system.attributes." + key + ".baseValue"]: current + 1 });
  }

  async acquireItem(itemData, options = {}) {
    // Nested GrantItem acquisition belongs to the same root transaction.
    if (options.transaction != null || this.type !== "character") return this._acquireItem(itemData, options);
    if (this._tmCreationTransaction) return ui.notifications.warn("Hay una operación de personaje en curso.");
    this._tmCreationTransaction = true;
    try {
      return await this._acquireItem(itemData, options);
    } finally {
      this._tmCreationTransaction = false;
    }
  }

  async _acquireItem(itemData, { stage = null, priceContext = null, mode = "purchased", sources = [], transaction = null, grantPath = [] } = {}) {
    if (this.type !== "character") return this.createEmbeddedDocuments("Item", [itemData]);
    const tx = transaction ?? [];
    const rootAcquisition = transaction === null;
    const rollback = async () => {
      if (!rootAcquisition) return;
      for (const created of [...tx].reverse()) {
        const current = this.items.get(created.id);
        if (current) await current.delete({ tmValidated: true });
      }
    };
    const failAcquisition = async (message) => {
      ui.notifications.warn(message);
      await rollback();
      return null;
    };

    const status = this.system.creation?.status ?? "complete";
    const resolvedStage = stage ?? (status === "building" ? "creation" : status === "rebuilding" ? "rebuilding" : "progression");
    const resolvedPriceContext = priceContext ?? (resolvedStage === "rebuilding" ? "creation" : null);
    const candidate = foundry.utils.deepClone(itemData);
    candidate.system ??= {};
    candidate.system.slug = normalizeSlug(candidate.system.slug || candidate.name);
    candidate.system.choices ??= {};
    const candidateKey = contentIdentityKey(candidate);
    if (grantPath.includes(candidateKey)) return failAcquisition("Ciclo GrantItem detectado: " + [...grantPath, candidateKey].join(" → ") + ".");

    if (["granted", "package"].includes(mode)) {
      const existing = duplicateIdentity([...this.items], candidate);
      if (existing) {
        const acquisition = foundry.utils.deepClone(existing.system.acquisition ?? {
          mode, stage: resolvedStage, sources: [], paid: { resource: "none", amount: 0, known: true }
        });
        acquisition.sources = Array.isArray(acquisition.sources) ? acquisition.sources : [];
        for (const source of sources) {
          const signature = JSON.stringify(source);
          if (!acquisition.sources.some((entry) => JSON.stringify(entry) === signature)) acquisition.sources.push(source);
        }
        await existing.update({ "system.acquisition": acquisition }, { tmValidated: true });
        return existing;
      }
    }

    const physical = isPhysicalPurchaseType(candidate.type);
    let preflight;
    if (physical && !(candidate.system.costs?.length) && mode === "purchased") {
      preflight = preflightPhysicalPurchase({
        actor: this,
        candidate,
        stage: resolvedStage,
        priceContext: resolvedPriceContext,
        expectedRevision: this.system.creation?.revision,
        mode,
        sources
      });
    } else {
      preflight = preflightAcquisition({
        actor: this,
        candidate,
        stage: resolvedStage,
        priceContext: resolvedPriceContext,
        expectedRevision: this.system.creation?.revision,
        mode,
        sources
      });
    }

    if (!preflight.valid) {
      return failAcquisition(preflight.issues.map((issue) => issue.message).join(" "));
    }

    const budget = deriveDevelopmentBudget(this, { skillKeys: Object.keys(TM_CONFIG.skills) });
    const resource = preflight.cost?.resource;
    const amount = Math.max(0, toNumber(preflight.cost?.amount));
    const available = resource === "pd" ? budget.pdAvailable
      : resource === "pr" ? budget.prAvailable
      : resource === "pei" ? budget.peiAvailable
      : resource === "currency" ? toNumber(this.system.currency?.totalCopper)
      : Number.POSITIVE_INFINITY;
    if (amount > available) return failAcquisition("Presupuesto insuficiente para adquirir " + candidate.name + ".");

    candidate.system.acquisition = preflight.acquisition;
    if(candidate.type==="formula" && preflight.cost?.resource==="pd"){
      candidate.system.known=true;
      candidate.system.quantity=0;
    }
    candidate.system.provenance ??= { sourceUuid:"", sourceSchemaVersion:0, sourceRevision:"" };
    const created = await this.createEmbeddedDocuments("Item", [candidate], { tmValidated: true });
    if (!created?.length) return failAcquisition("No se pudo crear " + candidate.name + ".");
    const createdItem = created[0];
    tx.push(createdItem);

    const nextPath = [...grantPath, candidateKey];
    for (const rule of Array.isArray(createdItem.system.rules) ? createdItem.system.rules : []) {
      if (rule?.key !== "GrantItem") continue;
      const target = (game.tierraMagica?.catalog ?? []).find((entry) =>
        entry.type === rule.itemType &&
        normalizeSlug(entry.system?.slug || entry.name) === normalizeSlug(rule.slug) &&
        (!rule.skill || entry.system?.skill === rule.skill)
      );
      if (!target) return failAcquisition("GrantItem de " + createdItem.name + " apunta a contenido inexistente: " + rule.itemType + ":" + rule.slug + ".");
      const granted = await this.acquireItem(target, {
        stage: resolvedStage,
        priceContext: resolvedPriceContext,
        mode: "granted",
        sources: [{ kind: "grant", uuid: createdItem.uuid, lifecycle: rule.lifecycle ?? "linked" }],
        transaction: tx,
        grantPath: nextPath
      });
      if (!granted) {
        await rollback();
        return null;
      }
    }

    if (rootAcquisition) {
      const updates = { "system.creation.revision": toNumber(this.system.creation?.revision) + 1 };
      if (resource === "currency" && amount) updates["system.currency.totalCopper"] = Math.max(0, toNumber(this.system.currency?.totalCopper) - amount);
      await this.update(updates);
    }
    return createdItem;
  }

  async completeCreation() {
    if (this.type !== "character") return null;
    if (!["building", "rebuilding"].includes(this.system.creation?.status)) return null;
    if (this._tmCreationTransaction) return ui.notifications.warn("Hay una operación de personaje en curso.");
    this._tmCreationTransaction = true;
    try {
      const validation = validateCreationState(this, { skillKeys: Object.keys(TM_CONFIG.skills) });
      const blocking = [...validation.issues, ...(this.system.derived?.ruleIssues ?? [])];
      if (blocking.length) return ui.notifications.warn("No puede completarse la creación: " + blocking.map((issue) => issue.message ?? issue.code).join(" "));
      const updates = completionUpdates(this);
      if (!updates) return ui.notifications.warn("El saldo inicial no es válido; revisá el equipo y la moneda.");
      updates["system.creation.revision"] = toNumber(this.system.creation?.revision) + 1;
      return await this.update(updates);
    } finally {
      this._tmCreationTransaction = false;
    }
  }

  async beginRebuild() {
    if (this.type !== "character") return null;
    if (!game.user?.isGM) return ui.notifications.warn("Solo el DJ puede abrir una reconstrucción autorizada.");
    if (this.system.creation?.status !== "complete" || this._tmCreationTransaction) return null;
    this._tmCreationTransaction = true;
    try {
      return await this.update({
        "system.creation.status": "rebuilding",
        "system.creation.revision": toNumber(this.system.creation?.revision) + 1
      });
    } finally {
      this._tmCreationTransaction = false;
    }
  }


  // Tirada de ataque referencial de PNJ: no añade Atributos/Habilidades de PJ,
  // no deduce el tipo de daño y no aplica daño automáticamente.
  async rollNpcAttack(index) {
    if (this.type !== "npc" || this.system.npcProfile?.enabled !== true) return null;
    const attacks=this.system.npcProfile.attacks ?? [];
    const attack=attacks[Math.floor(Number(index))];
    if (!attack || !Number.isFinite(Number(attack.bonus))) return null;
    const targets=[...new Map(
      [...(game.user.targets ?? [])].map((token)=>token?.actor).filter(Boolean)
        .map((actor)=>[actor.uuid ?? actor.id,actor])
    ).values()];
    if (targets.length > 1) return ui.notifications.warn("Selecciona un único objetivo para el ataque de PNJ.");
    const target=targets[0] ?? null;
    const defense=target ? resolveActorDefense(target,{kind:"normal"}).total : null;
    if (target && !Number.isFinite(defense)) {
      return ui.notifications.warn("El objetivo no tiene una Defensa general válida.");
    }
    const bonus=Number(attack.bonus);
    const roll=await new Roll(rollFormula("normal",bonus),this.getRollData()).evaluate();
    const dmg=attack.damage ?? "no especificado";
    const pen=Number(attack.penetration ?? 0);
    const escaped=foundry.utils.escapeHTML;
    const result=target
      ? ("<p>"+escaped(target.name)+": "+(attackHits(roll.total,defense)?"impacto":"fallo")+
          " frente a Defensa "+defense+".</p>")
      : "<p>Sin objetivo: la tirada no se compara con Defensa.</p>";
    return roll.toMessage({
      speaker:ChatMessage.getSpeaker({actor:this}),
      flavor:"<div class='tm-chat-card'><strong>PNJ — "+escaped(this.name)+
        ": "+escaped(String(attack.name))+"</strong><p>2d10 + "+bonus+
        " · Daño de perfil "+escaped(String(dmg))+" · Pen "+pen+
        (attack.notes?" · "+escaped(String(attack.notes)):"")+
        "</p>"+result+
        "<p>Referencia: el DJ resuelve el daño y sus efectos; no se aplica automáticamente.</p></div>",
      rollMode:game.settings.get("core","rollMode")
    });
  }

  async rollWeapon(item, { df = null, mode = "normal", modifier = 0, damageBonus = 0, penetrationBonus = 0, technique = "", protectionContext = {}, tmFrontal = false } = {}) {
    if (!item || item.type !== "weapon") return null;
    const selected = [...(game.user.targets ?? [])].map((token) => token?.actor).filter(Boolean);
    const uniqueTargets = [...new Map(selected.map((actor) => [actor.uuid ?? actor.id, actor])).values()];
    if (uniqueTargets.length !== 1) return ui.notifications.warn("El ataque requiere exactamente un objetivo válido.");
    const target = uniqueTargets[0];
    const targetDf = df ?? resolveActorDefense(target, { kind: "normal", frontal: tmFrontal === true }).total;
    const roll = await this.rollCheck({
      label: "Ataque con " + item.name,
      attributeKey: item.system.attackAttribute || "agi",
      skillKey: item.system.skill || "martialWeapons",
      df: targetDf,
      targetName:target.name,
      mode,
      modifier
    });
    const total = toNumber(roll?.rolls?.[0]?.total ?? roll?.roll?.total ?? roll?.total, Number.NaN);
    const hit = attackHits(total, targetDf);
    if (!hit) {
      await ChatMessage.create({
        speaker: ChatMessage.getSpeaker({ actor: this }),
        content:weaponMissChat({attacker:this.name,target:target.name,weapon:item.name,total,defense:targetDf})
      });
      return roll;
    }
    const impact = resolveWeaponImpact(item, this, target, { damageBonus, penetrationBonus, protectionContext });
    const canUpdate = target.canUserModify?.(game.user, "update") ?? target.isOwner ?? false;
    let delivery=impact.damage===0 ? {
      ok:true,
      healthBefore:target.system.resources?.health?.value??0,
      healthAfter:target.system.resources?.health?.value??0,
      applied:0
    } : null;
    if (impact.damage > 0 && canUpdate) {
      delivery = await applyHealthDamageAuthoritatively(target, impact.damage, { damageMode:impact.damageMode });
      if (!delivery.ok) ui.notifications.warn(delivery.error);
    }
    const pendingDamage = impact.damage > 0 && delivery?.ok!==true ? pendingDamageRequest({
      targetUuid: target.uuid, damage: impact.damage, source: item.name, attacker: this.name,
      damageType: impact.damageType, damageMode: impact.damageMode
    }) : null;
    await ChatMessage.create({
      speaker: ChatMessage.getSpeaker({ actor: this }),
      flags: pendingDamage ? { "tierra-magica": { pendingDamage } } : {},
      content:weaponImpactChat({
        attacker:this.name,target:target.name,weapon:item.name,total,defense:targetDf,
        impact:{...impact,damageTypeLabel:damageTypeLabel(impact.damageType,TM_CONFIG.damageTypes)},
        delivery,pending:Boolean(pendingDamage),technique
      })
    });
    return roll;
  }

  async dualWieldAttack(primary, secondary) {
    if (!primary || !secondary || primary.type !== "weapon" || secondary.type !== "weapon" || primary.id === secondary.id) {
      return ui.notifications.warn("Combate Dual requiere dos armas distintas.");
    }
    if (!this.items.some((entry) => entry.type === "technique" && normalizeSlug(entry.system?.slug || entry.name) === "combate-dual")) {
      return ui.notifications.warn(this.name + " no posee la Técnica Combate Dual.");
    }
    const compatible = (weapon) => /Ligera/i.test(String(weapon.system?.properties ?? ""));
    if (!compatible(primary) || !compatible(secondary)) return ui.notifications.warn("Combate Dual requiere armas Ligeras o expresamente compatibles.");
    const selected = [...(game.user.targets ?? [])].map((token) => token?.actor).filter(Boolean);
    const targets = [...new Map(selected.map((actor) => [actor.uuid ?? actor.id, actor])).values()];
    if (targets.length !== 1) return ui.notifications.warn("Combate Dual requiere exactamente un objetivo válido.");
    const target = targets[0];
    const defense = toNumber(target.system?.derived?.defense, Number.NaN);
    if (!Number.isFinite(defense)) return ui.notifications.warn("El objetivo no tiene una Defensa válida.");

    const results = [];
    let pendingTotal = 0;
    for (const [index, weapon] of [primary, secondary].entries()) {
      // El segundo ataque conserva Atributo y Habilidad, pero no recibe modificadores
      // circunstanciales extra: evita duplicar un bono de ataque completo en ambas armas.
      const roll = await this.rollCheck({
        label: "Combate Dual " + (index + 1) + ": " + weapon.name,
        attributeKey: weapon.system.attackAttribute || "agi",
        skillKey: weapon.system.skill || "lightWeapons",
        df: defense,
        modifier: -2
      });
      const total = toNumber(roll?.rolls?.[0]?.total ?? roll?.roll?.total ?? roll?.total, Number.NaN);
      if (attackHits(total, defense)) {
        const impact = resolveWeaponImpact(weapon, this, target);
        const canUpdate = target.canUserModify?.(game.user, "update") ?? target.isOwner ?? false;
        if (impact.damage > 0 && canUpdate) {
          const delivery = await applyHealthDamageAuthoritatively(target, impact.damage, { damageMode:impact.damageMode });
          if (!delivery.ok) {
            ui.notifications.warn(delivery.error);
            pendingTotal += impact.damage;
          }
        } else if (impact.damage > 0) pendingTotal += impact.damage;
        results.push({ roll, hit: true, damage: impact.damage, damageType:impact.damageType, damageMode:impact.damageMode });
      } else results.push({ roll, hit: false, damage: 0 });
    }
    const pendingModes = results.filter((entry) => entry.hit && entry.damage > 0).map((entry) => entry.damageMode);
    const pendingDamage = pendingDamageRequest({
      targetUuid: target.uuid, damage: pendingTotal, source: "Combate Dual", attacker: this.name,
      damageType: "special", damageMode: pendingModes.includes("lethal") ? "lethal" : "nonlethal"
    });
    await ChatMessage.create({
      speaker: ChatMessage.getSpeaker({ actor: this }),
      flags: pendingDamage ? { "tierra-magica": { pendingDamage } } : {},
      content: "<div class='tm-chat-card'><strong>Combate Dual</strong><p>" +
        results.map((result, index) => foundry.utils.escapeHTML([primary, secondary][index].name) + ": " +
          (result.hit ? result.damage + " daño" : "fallo")).join(" · ") + "</p></div>"
    });
    return results;
  }

  async sweepAttack(item) {
    if (!item || item.type !== "weapon") return null;
    if (!this.items.some((entry) => entry.type === "technique" && normalizeSlug(entry.system?.slug || entry.name) === "barrido")) {
      return ui.notifications.warn(this.name + " no posee la Técnica Barrido.");
    }
    const selected = [...(game.user.targets ?? [])].map((token) => token?.actor).filter(Boolean);
    const targets = [...new Map(selected.map((actor) => [actor.uuid ?? actor.id, actor])).values()];
    if (targets.length < 1 || targets.length > 2) return ui.notifications.warn("Barrido requiere uno o dos objetivos válidos.");
    const defenses = targets.map((target) => toNumber(target.system?.derived?.defense, Number.NaN));
    if (defenses.some((value) => !Number.isFinite(value))) return ui.notifications.warn("Barrido encontró una Defensa no válida.");
    const roll = await this.rollCheck({
      label: "Barrido con " + item.name,
      attributeKey: item.system.attackAttribute || "agi",
      skillKey: item.system.skill || "martialWeapons",
      df: Math.max(...defenses),
      modifier: -2
    });
    const total = toNumber(roll?.rolls?.[0]?.total ?? roll?.roll?.total ?? roll?.total, Number.NaN);
    for (let i = 0; i < targets.length; i += 1) {
      const target = targets[i];
      if (!attackHits(total, defenses[i])) continue;
      const impact = resolveWeaponImpact(item, this, target);
      const canUpdate = target.canUserModify?.(game.user, "update") ?? target.isOwner ?? false;
      let appliedDamage = impact.damage <= 0;
      if (impact.damage > 0 && canUpdate) {
        const delivery = await applyHealthDamageAuthoritatively(target, impact.damage, { damageMode:impact.damageMode });
        appliedDamage = delivery.ok;
        if (!delivery.ok) ui.notifications.warn(delivery.error);
      }
      const pendingDamage = impact.damage > 0 && !appliedDamage ? pendingDamageRequest({
        targetUuid: target.uuid, damage: impact.damage, source: "Barrido — " + item.name, attacker: this.name,
        damageType: impact.damageType, damageMode: impact.damageMode
      }) : null;
      await ChatMessage.create({
        speaker: ChatMessage.getSpeaker({ actor: this }),
        flags: pendingDamage ? { "tierra-magica": { pendingDamage } } : {},
        content: "<div class='tm-chat-card'><strong>Barrido — " + foundry.utils.escapeHTML(item.name) +
          "</strong><p>" + foundry.utils.escapeHTML(target.name) + ": " + impact.damage + " daño " +
          foundry.utils.escapeHTML(damageTypeLabel(impact.damageType, TM_CONFIG.damageTypes)) +
          (impact.damageMode === "nonlethal" ? " · No letal" : "") +
          (impact.severe ? " · <span class='tm-danger-text'>umbral de Daño Grave</span>" : "") +
          (pendingDamage ? " · <em>pendiente de aprobación del DJ</em>" : "") +
          ".</p></div>"
      });
    }
    return roll;
  }

  async useCombatTechnique(name, item) {
    if (!item || item.type !== "weapon") return null;
    const slug = normalizeSlug(name);
    const technique = this.items.find((entry) => entry.type === "technique" && normalizeSlug(entry.system?.slug || entry.name) === slug);
    if (!technique) return ui.notifications.warn(this.name + " no posee la Técnica " + name + ".");
    if (slug === "golpe-potente") return this.rollWeapon(item, { modifier: -2, damageBonus: 2, technique: technique.name });
    if (slug === "estocada-perforante") return this.rollWeapon(item, { modifier: -1, damageBonus: -1, penetrationBonus: 2, technique: technique.name });
    return ui.notifications.warn(technique.name + " requiere una resolución multiataque específica y no se ejecutará como un ataque ordinario.");
  }

  async rollDamage(item) {
    if (!item || item.type !== "weapon") return null;
    return ui.notifications.warn("El daño físico se resuelve únicamente como parte del ataque que lo autorizó.");
  }

  async useSpell(item, { tmAutomaticResolution = false } = {}) {
    if (!item || item.type !== "spell") return null;
    const method = String(item.system.method ?? "direct").toLowerCase() === "ritual" ? "ritual" : "direct";
    const operationalSkill = spellOperationalSkill(method);
    const operationalRank = toNumber(this.system.skills?.[operationalSkill]?.rank);
    const minimumRank = minimumSpellRank(item.system.grade);
    if (operationalRank < minimumRank) {
      return ui.notifications.warn(
        item.name + " requiere " + (TM_CONFIG.skills[operationalSkill]?.label ?? operationalSkill) +
        " " + (TM_CONFIG.rankLabels[minimumRank] ?? minimumRank) + " como competencia operativa."
      );
    }
    const requirementResult = evaluateRequirements(item.system.requirements, this);
    if (!requirementResult.valid) {
      const labels = requirementResult.issues.map((issue) => issue.message ?? issue.code).join(", ");
      return ui.notifications.warn("No se cumplen los requisitos de " + item.name + ": " + labels);
    }

    if (item.system.sustained) {
      const currentObjects = Array.isArray(this.system.magic?.sustainedObjectIds)
        ? this.system.magic.sustainedObjectIds.filter((id) => this.items.get(id)?.system?.enchantment?.attunedActorUuid === this.uuid)
        : [];
      const currentSpells = Array.isArray(this.system.magic?.sustainedSpellIds)
        ? this.system.magic.sustainedSpellIds.filter((id) => this.items.get(id)?.type === "spell")
        : [];
      const hasDouble = this.items.some((i) => i.type === "technique" && normalizeSlug(i.system?.slug || i.name) === "doble-sostenimiento");
      const limit = hasDouble ? 2 : 1;
      if (!currentSpells.includes(item.id) && currentObjects.length >= limit) {
        return ui.notifications.warn("El límite de Sostenimiento ya está ocupado por un Hechizo Vinculado de objeto.");
      }
    }

    const cost = Math.max(0, toNumber(item.system.manaCost));
    const payment = await withActorResourceLock(this, async () => {
      const mana = toNumber(this.system.resources?.mana?.value);
      const overload = mana < cost;
      if (overload && !(cost - mana === 1 && mana >= 1)) return { ok:false, reason:"mana" };
      if (overload && toNumber(this.system.status?.fatigue) >= 3) return { ok:false, reason:"collapsed" };

      if (overload) {
        await this.update({ "system.resources.mana.value": 0 });
        const roll = await this.rollCheck({
          label: "Sobrecarga: " + item.name,
          attributeKey: "vol",
          skillKey: "channeling",
          df: 17
        });
        const success = resolvedRollTotal(roll) >= 17;
        const previousFatigue = toNumber(this.system.status?.fatigue);
        await this.update({ "system.status.fatigue": previousFatigue >= 2 ? 3 : 2 });
        return { ok:true, overload:true, success, roll };
      }

      if (cost) await this.update({ "system.resources.mana.value": mana - cost });
      return { ok:true, overload:false, success:true, roll:null };
    });

    if (!payment.ok) {
      if (payment.reason === "collapsed") return ui.notifications.warn(this.name + " está Colapsado y no puede usar Sobrecarga.");
      return ui.notifications.warn(this.name + " no tiene Maná suficiente y no cumple las condiciones de Sobrecarga.");
    }
    if (payment.overload && !payment.success) {
      ui.notifications.warn("La Sobrecarga falla: el hechizo no se produce. La Pifia, si aparece, requiere una consecuencia mágica contextual.");
      return { tmSpellAborted: true, tmActionResolved: true, overload: true, roll: payment.roll };
    }

    const target = [...(game.user.targets ?? [])][0]?.actor;
    let df = toNumber(item.system.difficulty, 12);
    if (item.system.defense === "mental" && target) df = resolveActorDefense(target, { kind: "mental" }).total;
    if (item.system.defense === "body" && target) df = resolveActorDefense(target, { kind: "body" }).total;
    if (item.system.defense === "normal" && target) df = resolveActorDefense(target, { kind: "normal", kineticBarrier: true }).total;

    // La decisión se limita a esta invocación. No se reemplaza rollCheck del Actor:
    // otra tirada, incluso un hechizo concurrente, debe conservar su propia prueba.
    const result = tmAutomaticResolution
      ? { total: Number.POSITIVE_INFINITY, rolls: [{ total: Number.POSITIVE_INFINITY }], tmAutomaticSpell: true }
      : await this.rollCheck({
        label: "Hechizo: " + item.name + " · " + (TM_CONFIG.disciplines[item.system.discipline] ?? item.system.discipline),
        attributeKey: item.system.attribute || "int",
        skillKey: operationalSkill,
        df
      });

    if (item.system.sustained) await this.#beginSustainedSpell(item);
    return result;
  }

  async stopSustainedSpell(itemId) {
    const current = Array.isArray(this.system.magic?.sustainedSpellIds) ? [...this.system.magic.sustainedSpellIds] : [];
    if (!current.includes(itemId)) return;
    return this.update({ "system.magic.sustainedSpellIds": current.filter((id) => id !== itemId) });
  }

  async #beginSustainedSpell(item) {
    const current = Array.isArray(this.system.magic?.sustainedSpellIds)
      ? this.system.magic.sustainedSpellIds.filter((id) => this.items.get(id)?.type === "spell")
      : [];
    const objectIds = Array.isArray(this.system.magic?.sustainedObjectIds)
      ? this.system.magic.sustainedObjectIds.filter((id) => this.items.get(id)?.system?.enchantment?.attunedActorUuid === this.uuid)
      : [];
    const hasDouble = this.items.some((i) => i.type === "technique" && normalizeSlug(i.system?.slug || i.name) === "doble-sostenimiento");
    const limit = hasDouble ? 2 : 1;
    const spellSlots = Math.max(0, limit - objectIds.length);
    if (current.includes(item.id)) return;
    if (spellSlots <= 0) return;
    const retained = current.slice(Math.max(0, current.length - (spellSlots - 1)));
    await this.update({ "system.magic.sustainedSpellIds": [...retained, item.id] });
  }

  async useFormula(item) {
    if (!item || item.type !== "formula") return null;
    if (toNumber(item.system.quantity, 0) <= 0) return ui.notifications.warn("No hay una dosis preparada de " + item.name + ".");

    return withActorResourceLock(this, async () => {
      const family = String(item.system.family ?? "").trim().toLowerCase();
      const saturated = Array.isArray(this.system.alchemy?.saturatedFamilies) ? [...this.system.alchemy.saturatedFamilies] : [];
      if (item.system.saturating && family && saturated.includes(family)) {
        return ui.notifications.warn(this.name + " ya está Saturado por la familia " + family + ".");
      }

      const updates = {};
      const formulaSlug = normalizeSlug(item.system?.slug || item.name);
      if (formulaSlug === "pocion-restauradora" || formulaSlug === "balsamo-restaurador") {
        Object.assign(updates, boundedHealthRecoveryUpdates(this, 4).updates);
      } else if (formulaSlug === "pocion-de-recuperacion-arcana") {
        const mp = this.system.resources.mana;
        updates["system.resources.mana.value"] = Math.min(resourceMaximum(this, "mana"), toNumber(mp.value) + 3);
      } else {
        return ui.notifications.info(item.name + ": efecto contextual. Aplica la fórmula según su descripción.");
      }

      if (item.system.saturating && family) {
        updates["system.alchemy.saturatedFamilies"] = [...new Set([...saturated, family])];
      }
      await this.update(updates);
      await item.update({ "system.quantity": Math.max(0, toNumber(item.system.quantity, 0) - 1) });
      return ChatMessage.create({
        speaker: ChatMessage.getSpeaker({ actor: this }),
        content: "<div class='tm-chat-card'><strong>" + foundry.utils.escapeHTML(this.name) + " usa " + foundry.utils.escapeHTML(item.name) + "</strong><p>" + foundry.utils.escapeHTML(item.system.effect ?? "") + "</p></div>"
      });
    });
  }

  async performRitual(item, { assistantMana = 0 } = {}) {
    if (!item || item.type !== "ritual") return null;
    const directorCost = Math.max(0, toNumber(item.system.manaDirector));

    const usefulAssistants = Math.max(0, Math.floor(toNumber(item.system.usefulAssistants)));
    const assistantMax = Math.max(0, toNumber(item.system.manaAssistantMax));
    const requestedAssistantMana = Math.max(0, toNumber(assistantMana));
    const assistantCap = usefulAssistants * assistantMax;
    if (requestedAssistantMana > assistantCap) {
      return ui.notifications.warn("El aporte de asistentes excede el máximo definido por el ritual (" + assistantCap + " Maná).");
    }

    const paid = await withActorResourceLock(this, async () => {
      const mana = toNumber(this.system.resources?.mana?.value);
      if (mana < directorCost) return false;
      if (directorCost) await this.update({ "system.resources.mana.value": mana - directorCost });
      return true;
    });
    if (!paid) return ui.notifications.warn(this.name + " no tiene el Maná de Director requerido para " + item.name + ".");

    const roll = await this.rollCheck({
      label: "Ritual: " + item.name,
      attributeKey: item.system.attribute || "int",
      skillKey: "ritualism",
      df: toNumber(item.system.difficulty, 15)
    });
    const content = "<div class='tm-chat-card'><strong>" + foundry.utils.escapeHTML(item.name) +
      "</strong><p>Director: " + directorCost + " Maná · Asistentes declarados: " + requestedAssistantMana +
      " / " + assistantCap + " · Caudal requerido: " + Math.max(0, toNumber(item.system.flowRequired)) +
      "</p><p>El aporte de asistentes y el Caudal deben provenir de participantes/fuentes válidos; Foundry no crea ni descuenta esos recursos automáticamente.</p></div>";
    await ChatMessage.create({ speaker: ChatMessage.getSpeaker({ actor: this }), content });
    return roll;
  }

  async useDevice(item) {
    if (!item || item.type !== "device") return null;
    const condition = String(item.system.condition ?? "operative");
    if (condition === "disabled") return ui.notifications.warn(item.name + " está Deshabilitado.");
    const initialSupply = resolveDeviceEnergySupply(this, item);
    if (!initialSupply.valid) return ui.notifications.warn(initialSupply.issue);
    return withDeviceEnergyLock(initialSupply.root ?? initialSupply.source, async () => {
      const supply = resolveDeviceEnergySupply(this, item);
      if (!supply.valid) return ui.notifications.warn(supply.issue);
      const consumption = Math.max(0, toNumber(item.system.consumption));
      const plan = planDeviceEnergyConsumption(supply, consumption);
      if (!plan.valid) return ui.notifications.warn(item.name + ": " + plan.issue);
      const energyResult = await consumeDeviceEnergyAuthoritatively(this, item, consumption);
      if (!energyResult.ok) return ui.notifications.warn(energyResult.error);
      if (item.system.kineticDefense === true) {
        await this.update({
          "system.combat.kineticBarrierActive": true,
          "system.combat.kineticDefenseSource": item.name
        });
      }
      const surcharge = Math.max(0, toNumber(energyResult.couplerSurcharge));
      return ChatMessage.create({
        speaker: ChatMessage.getSpeaker({ actor: this }),
        content: "<div class='tm-chat-card'><strong>" + foundry.utils.escapeHTML(item.name) + "</strong><p>Consumo " +
          consumption + " E" + (surcharge ? " + " + surcharge + " E de Acoplador" : "") +
          " · Caudal efectivo " + supply.flow + ".</p><p>" + foundry.utils.escapeHTML(item.system.effect ?? "") + "</p></div>"
      });
    });
  }

  async overloadDevice(item) {
    if (!item || item.type !== "device") return null;
    if (!item.system.overloadAllowed) return ui.notifications.warn(item.name + " no admite Sobrecarga Controlada.");
    if (String(item.system.condition ?? "operative") !== "operative") {
      return ui.notifications.warn(item.name + " debe estar Operativo para intentar Sobrecarga Controlada.");
    }
    const initialSupply = resolveDeviceEnergySupply(this, item);
    if (!initialSupply.valid) return ui.notifications.warn(initialSupply.issue);
    return withDeviceEnergyLock(initialSupply.root ?? initialSupply.source, async () => {
      const supply = resolveDeviceEnergySupply(this, item);
      if (!supply.valid) return ui.notifications.warn(supply.issue);
      const consumption = Math.max(0, toNumber(item.system.consumption));
      if (consumption !== supply.flow + 1) {
        return ui.notifications.warn("Sobrecarga Controlada sólo es válida cuando falta exactamente 1 punto de Caudal.");
      }
      const plan = planDeviceEnergyConsumption(supply, consumption, { flowBonus:1 });
      if (!plan.valid) return ui.notifications.warn(item.name + ": " + plan.issue);
      const roll = await this.rollCheck({
        label: "Sobrecarga Controlada: " + item.name,
        attributeKey: "int",
        skillKey: "engineering",
        df: 16
      });
      const success = resolvedRollTotal(roll) >= 16;
      if (success) {
        const energyResult = await consumeDeviceEnergyAuthoritatively(this, item, consumption, { flowBonus:1 });
        if (!energyResult.ok) {
          ui.notifications.warn(energyResult.error);
          return { tmDeviceAborted:true, tmActionResolved:true, overload:true, roll };
        }
      }
      await item.update(
        { "system.condition": success ? "damaged" : "disabled" },
        { tmValidated:true, tmEnergyIntrinsic:true }
      );
      if (success && item.system.kineticDefense === true) {
        await this.update({
          "system.combat.kineticBarrierActive": true,
          "system.combat.kineticDefenseSource": item.name
        });
      }
      const outcome = success
        ? "La activación se resuelve con Caudal efectivo " + (supply.flow + 1) + ", consume su Energía y el dispositivo queda Dañado."
        : "La activación no se produce, no consume Energía y el dispositivo queda Deshabilitado.";
      await ChatMessage.create({
        speaker: ChatMessage.getSpeaker({ actor: this }),
        content: "<div class='tm-chat-card'><strong>Sobrecarga Controlada</strong><p>" +
          foundry.utils.escapeHTML(outcome) +
          "</p><p>Este deterioro es coste intrínseco y no admite mitigación ordinaria.</p></div>"
      });
      return roll;
    });
  }

  async chargeDeviceEnergyInterval(sourceItems, receiverItems, { forced = false } = {}) {
    const sources = Array.from(sourceItems ?? []).filter(Boolean);
    const receivers = Array.from(receiverItems ?? []).filter(Boolean);
    const preflight = planDeviceChargeInterval(this, sources, receivers, { forced });
    if (!preflight.valid) return ui.notifications.warn(preflight.issue);
    if (preflight.transferred <= 0) return ui.notifications.warn("No existe Energía transferible en este intervalo.");

    let roll = null;
    let forcedSuccess = false;
    if (forced) {
      roll = await this.rollCheck({
        label: "Carga forzada",
        attributeKey: "int",
        skillKey: "engineering",
        df: 16
      });
      forcedSuccess = resolvedRollTotal(roll) >= 16;
    }

    const result = await chargeDeviceEnergyAuthoritatively(this, sources, receivers, {
      forced,
      forcedSuccess
    });
    if (!result.ok) return ui.notifications.warn(result.error);

    const outcome = forced
      ? (forcedSuccess
        ? "Carga forzada exitosa: " + result.transferred + " E transferida(s); el acumulador queda Dañado."
        : "Carga forzada fallida: no se transfiere Energía y el acumulador queda Deshabilitado.")
      : "Recarga estable: " + result.transferred + " E transferida(s) durante 10 minutos.";
    await ChatMessage.create({
      speaker: ChatMessage.getSpeaker({ actor: this }),
      content: "<div class='tm-chat-card'><strong>Ingeniería energética</strong><p>" +
        foundry.utils.escapeHTML(outcome) + "</p></div>"
    });
    return forced ? { ...result, roll } : result;
  }





  async callFamiliar(familiar) {
    if (!familiar || familiar.type !== "familiar" || familiar.system.details?.ownerUuid !== this.uuid) return null;
    return ChatMessage.create({
      speaker: ChatMessage.getSpeaker({ actor: this }),
      content: "<div class='tm-chat-card'><strong>Llamada del Vínculo</strong><p>" + foundry.utils.escapeHTML(this.name) +
        " llama a " + foundry.utils.escapeHTML(familiar.name) + " mediante el vínculo aproximado. No teletransporta, no revela coordenadas y no garantiza obediencia.</p></div>"
    });
  }


  async rest(kind = "rest") {
    return withActorResourceLock(this, async () => {
      const updates = {};
      const hp = this.system.resources.health;
      const mp = this.system.resources.mana;
      const recovery = this.system.recovery ?? {};
      if (kind === "breather") {
        updates["system.alchemy.saturatedFamilies"] = [];
        await this.update(updates);
        return ui.notifications.info(this.name + ": Respiro completado. No recupera Vida ni Maná; limpia Saturación de preparaciones compatibles.");
      } else if (kind === "rest") {
        if (!recovery.healthUsed) {
          Object.assign(updates, boundedHealthRecoveryUpdates(this, toNumber(this.system.attributes.vig.value) + 2).updates);
          updates["system.recovery.healthUsed"] = true;
        }
        if (!recovery.manaUsed) {
          updates["system.resources.mana.value"] = Math.min(resourceMaximum(this, "mana"), toNumber(mp.value) + toNumber(this.system.attributes.vol.value) + 1);
          updates["system.recovery.manaUsed"] = true;
        }
      } else if (kind === "full") {
        const currentHealth = Math.max(0, toNumber(hp.value));
        const cap = healingCap(this);
        if (cap > currentHealth) {
          Object.assign(updates, boundedHealthRecoveryUpdates(this, cap - currentHealth).updates);
        }
        updates["system.resources.mana.value"] = resourceMaximum(this, "mana");
        updates["system.recovery.healthUsed"] = false;
        updates["system.recovery.manaUsed"] = false;
        updates["system.status.fatigue"] = 0;
      }
      const enchantedAtStart = kind === "full"
        ? [...this.items].filter((item) => {
            const enchant=item.system?.enchantment;
            return enchant &&
              Number(enchant.grade ?? 0) > 0 &&
              enchant.seal !== true &&
              String(enchant.attunedActorUuid ?? "") === String(this.uuid) &&
              String(item.system?.condition ?? "operative") === "operative" &&
              enchant.rechargeBlocked !== true;
          })
        : [];
      await this.update(updates);
      if (kind === "full") {
        for (const item of enchantedAtStart) {
          if (String(item.system?.enchantment?.attunedActorUuid ?? "") !== String(this.uuid)) continue;
          if (String(item.system?.condition ?? "operative") !== "operative") continue;
          const maximum=Math.max(0,toNumber(item.system?.enchantment?.reserve?.max));
          await item.update({ "system.enchantment.reserve.value": maximum }, { tmValidated:true, tmCraftingMagic:true });
        }
      }
    });
  }

  _buildSkillBreakdown(skillKey, skill, prepared = this._tmRulePreparation) {
    const rank = toNumber(skill.rankBonus ?? rankBonus(skill.effectiveRank ?? skill.rank, TM_CONFIG.rankBonuses));
    const temporary = toNumber(skill.temporary);
    const other = toNumber(skill.other);
    const sources = [];

    for (const modifier of modifiersForSelector(prepared, "skill." + skillKey)) {
      const item = modifier.sourceItemId ? this.items.get(modifier.sourceItemId) : null;
      const category = this._skillSourceCategory(item?.type);
      sources.push({
        itemId: modifier.sourceItemId,
        name: modifier.sourceItemName || item?.name || "Regla",
        itemType: item?.type ?? "",
        category,
        categoryLabel: this._skillSourceCategoryLabel(category),
        label: modifier.label ?? "",
        value: toNumber(modifier.value)
      });
    }

    const totalFor = (category) => sources
      .filter((source) => source.category === category)
      .reduce((sum, source) => sum + toNumber(source.value), 0);

    const specialization = totalFor("specialization");
    const equipment = totalFor("equipment");
    const technique = totalFor("technique");
    const magic = totalFor("magic");
    const trait = totalFor("trait");
    const itemOther = totalFor("other");
    const sourceTotal = specialization + equipment + technique + magic + trait + itemOther;

    return {
      rank,
      baseRank: toNumber(skill.baseRank ?? skill.rank),
      grantedRank: toNumber(skill.grantedRank),
      effectiveRank: toNumber(skill.effectiveRank ?? skill.rank),
      specialization,
      equipment,
      technique,
      magic,
      trait,
      itemOther,
      temporary,
      other,
      sourceTotal,
      total: rank + sourceTotal + temporary + other,
      sources
    };
  }

  #skillModifierItemActive(item) {
    if (!item?.system) return false;
    const enabled = item.system.skillModifiersActive !== false;
    if (!enabled) return false;

    if (["weapon", "armor", "shield", "equipment"].includes(item.type)) {
      return Boolean(item.system.equipped);
    }

    if (item.type === "spell") {
      return item.system.skillModifiersActive === true;
    }

    return true;
  }

  _skillSourceCategory(type) {
    if (type === "specialization") return "specialization";
    if (["weapon", "armor", "shield", "equipment"].includes(type)) return "equipment";
    if (type === "technique") return "technique";
    if (type === "spell") return "magic";
    if (type === "trait") return "trait";
    return "other";
  }

  _skillSourceCategoryLabel(category) {
    return {
      specialization: "Especialización",
      equipment: "Equipo",
      technique: "Técnica",
      magic: "Magia",
      trait: "Rasgo",
      other: "Otro"
    }[category] ?? "Otro";
  }

  #skillDialogSummary(breakdown) {
    const rows = [
      ["Rango", breakdown.rank],
      ["Especialización", breakdown.specialization],
      ["Equipo", breakdown.equipment],
      ["Técnica", breakdown.technique],
      ["Magia", breakdown.magic],
      ["Rasgo", breakdown.trait],
      ["Temporal", breakdown.temporary],
      ["Otros", breakdown.other + breakdown.itemOther]
    ];
    const rowHtml = rows.map(([label, value]) =>
      "<span>" + label + " <strong>" + this.#signed(value) + "</strong></span>"
    ).join("");
    return "<div class='tm-roll-breakdown tm-roll-breakdown-dialog'>" +
      "<div>" + rowHtml + "</div><p>Total de Habilidad <strong>" + this.#signed(breakdown.total) + "</strong></p></div>";
  }

  #skillBreakdownHtml(skillKey, attribute, rollModifier) {
    const skill = this.system.skills?.[skillKey];
    const breakdown = skill?.breakdown;
    if (!breakdown) return "";
    const rows = [
      ["Atributo", attribute],
      ["Rango", breakdown.rank],
      ["Especialización", breakdown.specialization],
      ["Equipo", breakdown.equipment],
      ["Técnica", breakdown.technique],
      ["Magia", breakdown.magic],
      ["Rasgo", breakdown.trait],
      ["Temporal", breakdown.temporary],
      ["Otros", breakdown.other + breakdown.itemOther]
    ];
    if (toNumber(rollModifier)) rows.push(["Mod. tirada", toNumber(rollModifier)]);

    const sourceHtml = breakdown.sources.length
      ? "<ul>" + breakdown.sources.map((source) =>
          "<li>" + foundry.utils.escapeHTML(source.name) +
          (source.label ? " · " + foundry.utils.escapeHTML(source.label) : "") +
          " <strong>" + this.#signed(source.value) + "</strong></li>"
        ).join("") + "</ul>"
      : "";

    return "<div class='tm-roll-breakdown'><div>" +
      rows.map(([label, value]) => "<span>" + label + " <strong>" + this.#signed(value) + "</strong></span>").join("") +
      "</div>" + sourceHtml + "</div>";
  }

  #signed(value) {
    const number = toNumber(value);
    return (number >= 0 ? "+" : "") + number;
  }

  async #chooseAttribute(skillKey) {
    return TM_CONFIG.skills[skillKey]?.suggestedAttribute ?? "int";
  }
}
