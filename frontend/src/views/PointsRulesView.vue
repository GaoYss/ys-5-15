<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import StatusBanner from '../components/StatusBanner.vue'
import { useLoyaltyData } from '../stores/useLoyaltyData'

const { state, refreshAll, updateRule, trialCalc } = useLoyaltyData()

const editingId = ref(null)
const form = reactive({
  name: '',
  description: '',
  amount_per_point: 10,
  multiplier: 1,
  active: true
})

const trialAmount = ref(100)
const trialResult = ref(null)

onMounted(refreshAll)

function startEdit(rule) {
  editingId.value = rule.id
  form.name = rule.name
  form.description = rule.description
  form.amount_per_point = rule.amount_per_point
  form.multiplier = rule.multiplier
  form.active = rule.active
  trialAmount.value = 100
  trialResult.value = null
  runTrialCalc()
}

function cancelEdit() {
  editingId.value = null
  trialResult.value = null
}

async function runTrialCalc() {
  if (!form.amount_per_point || !form.multiplier || !trialAmount.value) {
    trialResult.value = null
    return
  }
  try {
    const result = await trialCalc({
      amount: Number(trialAmount.value),
      amount_per_point: Number(form.amount_per_point),
      multiplier: Number(form.multiplier)
    })
    trialResult.value = result
  } catch (e) {
    trialResult.value = null
  }
}

watch(
  () => [form.amount_per_point, form.multiplier, trialAmount.value],
  () => {
    if (editingId.value) {
      runTrialCalc()
    }
  }
)

async function saveRule() {
  await updateRule(editingId.value, {
    name: form.name,
    description: form.description,
    amount_per_point: Number(form.amount_per_point),
    multiplier: Number(form.multiplier),
    active: form.active
  })
  editingId.value = null
  trialResult.value = null
}

const statusBadge = (active) =>
  active ? { text: '启用中', class: 'success' } : { text: '已停用', class: 'neutral' }
</script>

<template>
  <section class="view-stack">
    <div class="section-header">
      <div>
        <p class="eyebrow">Point Rules</p>
        <h2>积分规则</h2>
      </div>
      <StatusBanner :error="state.error" :notice="state.notice" :loading="state.loading" />
    </div>

    <div class="rules-list">
      <article v-for="rule in state.rules" :key="rule.id" class="rule-card panel">
        <template v-if="editingId !== rule.id">
          <header class="rule-header">
            <div>
              <h3>{{ rule.name }}</h3>
              <p class="rule-desc">{{ rule.description }}</p>
            </div>
            <div class="rule-actions">
              <span :class="['status', statusBadge(rule.active).class]">
                {{ statusBadge(rule.active).text }}
              </span>
              <button class="secondary-button" @click="startEdit(rule)">编辑</button>
            </div>
          </header>
          <div class="rule-meta">
            <div class="meta-item">
              <span>每积分消费</span>
              <strong>{{ rule.amount_per_point }} 元</strong>
            </div>
            <div class="meta-item">
              <span>积分倍率</span>
              <strong>× {{ rule.multiplier }}</strong>
            </div>
          </div>
        </template>

        <template v-else>
          <form class="rule-edit-form" @submit.prevent="saveRule">
            <h3>编辑规则</h3>
            <div class="form-grid">
              <label>
                规则名称
                <input v-model="form.name" type="text" />
              </label>
              <label>
                规则描述
                <input v-model="form.description" type="text" />
              </label>
              <label>
                每积分消费（元）
                <input v-model.number="form.amount_per_point" min="0.01" step="0.01" type="number" />
              </label>
              <label>
                积分倍率
                <input v-model.number="form.multiplier" min="0.1" step="0.1" type="number" />
              </label>
              <label class="checkbox-label">
                <input v-model="form.active" type="checkbox" />
                <span>启用该规则</span>
              </label>
            </div>

            <div class="trial-section">
              <h4>试算</h4>
              <div class="trial-row">
                <label class="trial-amount-label">
                  样例金额
                  <input v-model.number="trialAmount" min="1" step="1" type="number" />
                </label>
                <div class="trial-result">
                  <span v-if="trialResult" class="trial-formula">{{ trialResult.formula }}</span>
                  <strong v-if="trialResult" class="trial-points">
                    = {{ trialResult.points }} 积分
                  </strong>
                  <span v-else class="trial-hint">调整参数后自动试算</span>
                </div>
              </div>
              <p class="trial-note">试算不产生流水，保存规则后实际积分入账与试算口径一致。</p>
            </div>

            <div class="form-actions">
              <button type="button" class="ghost-button" @click="cancelEdit">取消</button>
              <button type="submit" class="primary-button">保存规则</button>
            </div>
          </form>
        </template>
      </article>
    </div>
  </section>
</template>

<style scoped>
.rules-list {
  display: grid;
  gap: 16px;
}

.rule-card {
  padding: 22px;
}

.rule-header {
  align-items: flex-start;
  display: grid;
  gap: 16px;
  grid-template-columns: 1fr auto;
  margin-bottom: 16px;
}

.rule-header h3 {
  margin: 0 0 6px;
}

.rule-desc {
  color: #695f55;
  margin: 0;
}

.rule-actions {
  align-items: center;
  display: flex;
  gap: 12px;
}

.secondary-button {
  background: #fff;
  border: 1px solid #d9cbbb;
  border-radius: 8px;
  color: #4d463f;
  font-weight: 700;
  min-height: 36px;
  padding: 8px 14px;
}

.secondary-button:hover {
  background: #fbf6ee;
}

.rule-meta {
  display: flex;
  gap: 32px;
}

.meta-item {
  display: grid;
  gap: 4px;
}

.meta-item span {
  color: #74695f;
  font-size: 13px;
}

.meta-item strong {
  color: #19312d;
  font-size: 18px;
}

.rule-edit-form {
  display: grid;
  gap: 20px;
}

.rule-edit-form h3 {
  margin: 0;
}

.form-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(2, 1fr);
}

.checkbox-label {
  align-items: center;
  display: flex !important;
  flex-direction: row !important;
  gap: 8px;
}

.checkbox-label input {
  width: auto;
  min-height: auto;
}

.checkbox-label span {
  color: #4d463f;
  font-size: 14px;
  font-weight: 700;
}

.trial-section {
  background: #f5f1ea;
  border-radius: 8px;
  padding: 18px;
}

.trial-section h4 {
  color: #c45f35;
  margin: 0 0 14px;
}

.trial-row {
  align-items: end;
  display: grid;
  gap: 16px;
  grid-template-columns: 200px 1fr;
}

.trial-amount-label {
  margin: 0;
}

.trial-result {
  align-items: center;
  display: flex;
  gap: 12px;
  min-height: 42px;
}

.trial-formula {
  color: #695f55;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 14px;
}

.trial-points {
  color: #2f7d50;
  font-size: 22px;
}

.trial-hint {
  color: #9b8f84;
  font-size: 14px;
}

.trial-note {
  color: #74695f;
  font-size: 12px;
  margin: 12px 0 0;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.ghost-button {
  background: transparent;
  border: 1px solid #d9cbbb;
  border-radius: 8px;
  color: #4d463f;
  font-weight: 700;
  min-height: 42px;
  padding: 10px 16px;
}

.ghost-button:hover {
  background: #fff;
}

@media (max-width: 720px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .trial-row {
    grid-template-columns: 1fr;
  }

  .rule-meta {
    flex-wrap: wrap;
    gap: 16px;
  }
}
</style>
