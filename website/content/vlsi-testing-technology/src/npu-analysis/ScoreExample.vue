<script setup>
import {computed, ref} from "vue";
// Digits #67. Only the column for class 9 can change.
const bit = ref(9), stuck = ref(1), width = ref(0);
const groups = [581,398,531,2986,-50,-180,-747,392];
const signed = value => (value << 16) >> 16;
const protectedBit = computed(() => bit.value >= 16-width.value);
const trace = computed(() => {
  let s = -1164;
  return groups.map((add,i) => {
    const before = signed(s+add);
    const a = signed(stuck.value ? before | (1<<bit.value) : before & ~(1<<bit.value));
    s = protectedBit.value ? before : a;
    return {i:i+1, add, before, a, after:s, delta:s-before};
  });
});
const score = computed(() => trace.value[7].after);
const active = computed(() => trace.value.filter(t=>t.before!==t.a).length);
</script>

<template>
<div class="npu-worked">
  <div class="choices">
    <label>故障位号
      <select v-model.number="bit"><option v-for="n in 16" :key="n" :value="n-1">{{ n-1 }}{{ n===16 ? '（符号位）':'' }}</option></select>
    </label>
    <label>固定值
      <select v-model.number="stuck"><option :value="0">0（SA0）</option><option :value="1">1（SA1）</option></select>
    </label>
    <label>保护高几位
      <select v-model.number="width"><option v-for="n in 17" :key="n" :value="n-1">{{ n-1 }}</option></select>
    </label>
    <button type="button" @click="bit=9; stuck=1; width=0">恢复例题</button>
  </div>
  <p aria-live="polite" class="result">数字 9 得 <b>{{ score }}</b> 分，数字 5 得 <b>3022</b> 分。模型判为 <b>{{ score>3022 ? 9:5 }}</b>。
    {{ score===2747 ? '十个分数均与无故障时相同。' : score>3022 ? '预测从正确变为错误。' : '分数已改变，预测标签依然正确。' }}
  </p>
  <p>故障激活 {{ active }} 次。{{ protectedBit ? '这一位有三个副本，另外两份正确值决定表决结果。' : '这一位只有一份，写入的值直接参与后续运算。' }}</p>
  <div class="scroll">
  <table>
    <thead><tr><th>轮次</th><th>本轮乘积和</th><th>强制前</th><th>强制后 A</th><th>传给下一轮的值</th><th>本轮净变化</th></tr></thead>
    <tbody><tr v-for="t in trace" :key="t.i" :class="{hit:t.a!==t.before}">
      <td>{{t.i}}</td><td>{{t.add}}</td><td>{{t.before}}</td><td>{{t.a}}</td><td>{{t.after}}</td><td>{{t.delta>0?'+':''}}{{t.delta}}</td>
    </tr></tbody>
  </table>
  </div>
</div>
</template>

<style scoped>
.npu-worked {margin:1.4rem 0}
.choices {display:flex;flex-wrap:wrap;gap:1rem;align-items:end}
.choices label {display:grid;gap:.3rem;font-size:.95rem}
.choices select,.choices button {font:inherit;border:1px solid #819d98;border-radius:4px;padding:.48rem .68rem;background:var(--vp-c-bg,#fff);color:inherit;cursor:pointer}
.choices button {background:#075d57;color:white}
.result {border-left:4px solid #0d766e;padding:.7rem 1rem;background:#0d766e11}
.scroll {overflow-x:auto}
.scroll table {width:100%;display:table;font-size:.96rem;white-space:nowrap;font-variant-numeric:tabular-nums}
.scroll td,.scroll th {text-align:right}
.hit td:nth-child(4) {background:#ed9a4133;font-weight:700}
</style>
