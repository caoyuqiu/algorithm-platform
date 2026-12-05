<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { ApiError } from "../api/http";
import {
  fetchHeatmap,
  fetchStatsOverview,
  type HeatmapDay,
  type HeatmapResponse,
  type LanguageStat,
  type StatsOverview
} from "../api/stats";

const props = defineProps<{ userId: number }>();

interface RangeOption {
  days: number;
  label: string;
}

const RANGES: RangeOption[] = [
  { days: 30, label: "近 30 天" },
  { days: 90, label: "近 90 天" },
  { days: 365, label: "近一年" }
];

const heatmap = ref<HeatmapResponse | null>(null);
const overview = ref<StatsOverview | null>(null);
const loading = ref(false);
const error = ref("");
const hovered = ref<HeatmapDay | null>(null);
const rangeDays = ref(365);
const language = ref("");
const languageOptions = ref<LanguageStat[]>([]);

const rangeLabel = computed(
  () => RANGES.find((item) => item.days === rangeDays.value)?.label ?? "近一年"
);
const monthlyTrend = computed(() => rangeDays.value > 90);

async function load() {
  if (!props.userId) return;
  loading.value = true;
  error.value = "";
  try {
    const lang = language.value || undefined;
    const [h, o] = await Promise.all([
      fetchHeatmap(props.userId, rangeDays.value, lang),
      fetchStatsOverview(props.userId, rangeDays.value, lang)
    ]);
    heatmap.value = h;
    overview.value = o;
    if (o.languageOptions?.length) {
      languageOptions.value = o.languageOptions;
    }
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "统计数据加载失败";
  } finally {
    loading.value = false;
  }
}

watch([() => props.userId, rangeDays, language], load, { immediate: true });

/* ---------------- 热力图 ---------------- */
const LEVEL_COLORS = ["#ebedf0", "#cfe3ff", "#8ec2fc", "#3b82f6", "#1d4ed8"];
const WEEKDAYS = ["日", "一", "二", "三", "四", "五", "六"];

const weeks = computed<(HeatmapDay | null)[][]>(() => {
  const items = heatmap.value?.items ?? [];
  if (!items.length) return [];
  const lead = new Date(items[0].date + "T00:00:00").getDay();
  const cells: (HeatmapDay | null)[] = new Array(lead).fill(null);
  cells.push(...items);
  while (cells.length % 7 !== 0) cells.push(null);
  const columns: (HeatmapDay | null)[][] = [];
  for (let i = 0; i < cells.length; i += 7) columns.push(cells.slice(i, i + 7));
  return columns;
});

const monthLabels = computed<string[]>(() => {
  let previous = "";
  return weeks.value.map((week) => {
    const first = week.find((day) => day !== null && Number(day.date.slice(8, 10)) <= 7) as
      | HeatmapDay
      | undefined;
    if (!first) return "";
    const label = `${Number(first.date.slice(5, 7))}月`;
    if (label === previous) return "";
    previous = label;
    return label;
  });
});

function level(total: number): number {
  if (total <= 0) return 0;
  if (total < 3) return 1;
  if (total < 6) return 2;
  if (total < 10) return 3;
  return 4;
}

function cellColor(day: HeatmapDay | null): string {
  return LEVEL_COLORS[day ? level(day.total) : 0];
}

function tooltip(day: HeatmapDay | null): string {
  if (!day) return "";
  return `${day.date}：提交 ${day.total} 次，通过 ${day.accepted} 次`;
}

/* ---------------- 难度环形图 ---------------- */
const DIFF_COLORS: Record<string, string> = { EASY: "#22c55e", MEDIUM: "#f59e0b", HARD: "#ef4444" };
const DIFF_LABELS: Record<string, string> = { EASY: "简单", MEDIUM: "中等", HARD: "困难" };
const LANG_COLORS = ["#2563eb", "#0ea5e9", "#14b8a6", "#8b5cf6", "#f59e0b", "#ef4444"];
const RING_R = 54;
const RING_C = 2 * Math.PI * RING_R;

const solvedTotal = computed(
  () => overview.value?.difficulty.reduce((sum, item) => sum + item.solved, 0) ?? 0
);

const ringSegments = computed(() => {
  let offset = 0;
  return (overview.value?.difficulty ?? []).map((item) => {
    const length = solvedTotal.value ? (item.solved / solvedTotal.value) * RING_C : 0;
    const segment = {
      name: item.difficulty,
      label: DIFF_LABELS[item.difficulty] ?? item.difficulty,
      color: DIFF_COLORS[item.difficulty] ?? "#94a3b8",
      solved: item.solved,
      attempted: item.attempted,
      dash: `${length} ${RING_C - length}`,
      offset: -offset
    };
    offset += length;
    return segment;
  });
});

/* ---------------- 分类 / 语言条形图 ---------------- */
const topCategories = computed(() => {
  const list = overview.value?.categories ?? [];
  return list.slice(0, 8).map((item) => ({
    ...item,
    percent: item.attempted ? Math.round((item.solved / item.attempted) * 100) : 0
  }));
});

const maxCategoryAttempted = computed(() =>
  Math.max(1, ...topCategories.value.map((item) => item.attempted))
);

const languages = computed(() => {
  const list = overview.value?.languages ?? [];
  const total = list.reduce((sum, item) => sum + item.total, 0) || 1;
  return list.slice(0, 6).map((item) => ({
    ...item,
    percent: Math.round((item.total / total) * 100)
  }));
});

function langLabel(language: string): string {
  const map: Record<string, string> = { cpp: "C++", c: "C", java: "Java", python: "Python" };
  return map[language.toLowerCase()] ?? language;
}

/* ---------------- 近 30 天趋势 ---------------- */
const TREND_W = 660;

const trend = computed(() => overview.value?.trend ?? []);
const trendMax = computed(() => Math.max(1, ...trend.value.map((item) => item.total)));
const trendSlot = computed(() => (TREND_W - 40) / Math.max(1, trend.value.length));

const trendBars = computed(() =>
  trend.value.map((item, index) => {
    const width = Math.max(3, trendSlot.value - 4);
    return {
      ...item,
      x: 24 + index * trendSlot.value,
      width,
      height: (item.total / trendMax.value) * 110,
      acceptedHeight: (item.accepted / trendMax.value) * 110,
      label: `${item.date.slice(5)}：提交 ${item.total}，通过 ${item.accepted}`
    };
  })
);

function trendLabel(date: string): string {
  return date.length > 7 ? `${Number(date.slice(5, 7))}月` : date.slice(5);
}

const trendLabels = computed(() => {
  const list = trend.value;
  if (list.length < 3) return [];
  return [0, Math.floor(list.length / 2), list.length - 1].map((index) => ({
    x: 24 + index * trendSlot.value + trendSlot.value / 2,
    text: trendLabel(list[index].date)
  }));
});
</script>

<template>
  <div class="stats-panel">
    <div class="stats-toolbar">
      <div class="range-chips">
        <button
          v-for="item in RANGES"
          :key="item.days"
          type="button"
          class="chip-btn"
          :class="{ active: rangeDays === item.days }"
          @click="rangeDays = item.days"
        >
          {{ item.label }}
        </button>
      </div>
      <label class="lang-filter">
        <span class="text-muted text-xs">提交语言</span>
        <select v-model="language">
          <option value="">全部语言</option>
          <option v-for="opt in languageOptions" :key="opt.language" :value="opt.language">
            {{ langLabel(opt.language) }}
          </option>
        </select>
      </label>
    </div>

    <div v-if="error" class="form-error">{{ error }}</div>

    <!-- 提交热力图 -->
    <div class="card heatmap-card">
      <div class="card-head">
        <h3 class="card-title">提交热力图</h3>
        <span class="text-muted text-xs" v-if="heatmap">
          {{ rangeLabel }}提交 {{ heatmap.totalSubmissions }} 次 · 通过 {{ heatmap.acceptedSubmissions }} 次
        </span>
      </div>
      <div v-if="overview && overview.totalSubmissions === 0 && language" class="empty-tip">
        当前筛选条件下没有提交记录
      </div>

      <div v-if="heatmap" class="heatmap-summary">
        <span><b>{{ heatmap.activeDays }}</b> 活跃天数</span>
        <span><b>{{ heatmap.currentStreak }}</b> 当前连续</span>
        <span><b>{{ heatmap.longestStreak }}</b> 最长连续</span>
        <span class="heatmap-hint">
          {{ hovered ? tooltip(hovered) : "悬停方格查看当天提交情况" }}
        </span>
      </div>

      <div v-if="heatmap" class="heatmap-scroll">
        <div class="heatmap">
          <div class="weekday-col">
            <span v-for="(name, index) in WEEKDAYS" :key="name" class="weekday">
              {{ index % 2 === 1 ? name : "" }}
            </span>
          </div>
          <div class="heatmap-main">
            <div class="months">
              <span v-for="(label, index) in monthLabels" :key="index" class="month">{{ label }}</span>
            </div>
            <div class="weeks">
              <div v-for="(week, wi) in weeks" :key="wi" class="week">
                <span
                  v-for="(day, di) in week"
                  :key="di"
                  class="cell"
                  :style="{ background: cellColor(day) }"
                  :title="tooltip(day)"
                  @mouseenter="hovered = day"
                  @mouseleave="hovered = null"
                ></span>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-else-if="!loading" class="empty-tip">暂无提交数据</div>

      <div class="heatmap-legend">
        <span class="text-muted text-xs">少</span>
        <span v-for="color in LEVEL_COLORS" :key="color" class="legend-cell" :style="{ background: color }"></span>
        <span class="text-muted text-xs">多</span>
      </div>
    </div>

    <!-- 图表区 -->
    <div v-if="overview" class="chart-grid">
      <!-- 难度分布 -->
      <div class="card chart-card">
        <h3 class="card-title">难度分布</h3>
        <div class="donut-wrap">
          <svg width="140" height="140" viewBox="0 0 140 140">
            <circle cx="70" cy="70" :r="RING_R" fill="none" stroke="#eef2f7" stroke-width="14" />
            <circle
              v-for="seg in ringSegments"
              :key="seg.name"
              cx="70"
              cy="70"
              :r="RING_R"
              fill="none"
              :stroke="seg.color"
              stroke-width="14"
              :stroke-dasharray="seg.dash"
              :stroke-dashoffset="seg.offset"
              transform="rotate(-90 70 70)"
              stroke-linecap="butt"
            />
            <text x="70" y="67" text-anchor="middle" class="donut-num">{{ solvedTotal }}</text>
            <text x="70" y="85" text-anchor="middle" class="donut-sub">已解决</text>
          </svg>
          <ul class="legend-list">
            <li v-for="seg in ringSegments" :key="seg.name">
              <span class="legend-dot" :style="{ background: seg.color }"></span>
              <span class="legend-name">{{ seg.label }}</span>
              <span class="legend-val">{{ seg.solved }} / {{ seg.attempted }}</span>
            </li>
          </ul>
        </div>
      </div>

      <!-- 语言分布 -->
      <div class="card chart-card">
        <h3 class="card-title">语言分布</h3>
        <div v-if="languages.length" class="bar-list">
          <div v-for="(item, index) in languages" :key="item.language" class="bar-row">
            <span class="bar-name">{{ langLabel(item.language) }}</span>
            <div class="bar-track">
              <div class="bar-fill" :style="{ width: item.percent + '%', background: LANG_COLORS[index % LANG_COLORS.length] }"></div>
            </div>
            <span class="bar-val">{{ item.total }}</span>
          </div>
        </div>
        <div v-else class="empty-tip">暂无提交</div>
      </div>

      <!-- 分类分布 -->
      <div class="card chart-card wide">
        <h3 class="card-title">分类掌握度 <span class="text-muted text-xs">（已解决 / 尝试）</span></h3>
        <div v-if="topCategories.length" class="cat-list">
          <div v-for="item in topCategories" :key="item.category" class="cat-row">
            <span class="cat-name">{{ item.category }}</span>
            <div class="bar-track">
              <div class="bar-fill" :style="{ width: (item.attempted / maxCategoryAttempted) * 100 + '%' }"></div>
              <div
                class="bar-inner"
                :style="{ width: (item.attempted / maxCategoryAttempted) * (item.percent / 100) * 100 + '%' }"
              ></div>
            </div>
            <span class="bar-val">{{ item.solved }} / {{ item.attempted }}</span>
          </div>
        </div>
        <div v-else class="empty-tip">暂无提交</div>
      </div>
    </div>

    <!-- 近 30 天趋势 -->
    <div v-if="overview" class="card chart-card">
      <div class="card-head">
        <h3 class="card-title">{{ rangeLabel }}提交趋势{{ monthlyTrend ? "（按月）" : "" }}</h3>
        <span class="trend-legend">
          <span class="legend-cell" style="background: #bfdbfe"></span>提交
          <span class="legend-cell" style="background: #2563eb; margin-left: 10px"></span>通过
        </span>
      </div>
      <svg class="trend-svg" :viewBox="`0 0 ${TREND_W} 150`" preserveAspectRatio="none">
        <line x1="20" y1="130" :x2="TREND_W - 10" y2="130" stroke="#eaecf0" />
        <g v-for="bar in trendBars" :key="bar.date">
          <rect :x="bar.x" :y="130 - bar.height" :width="bar.width" :height="bar.height" rx="2" fill="#bfdbfe">
            <title>{{ bar.label }}</title>
          </rect>
          <rect :x="bar.x" :y="130 - bar.acceptedHeight" :width="bar.width" :height="bar.acceptedHeight" rx="2" fill="#2563eb">
            <title>{{ bar.label }}</title>
          </rect>
        </g>
        <text v-for="label in trendLabels" :key="label.text" :x="label.x" y="146" text-anchor="middle" class="axis-label">
          {{ label.text }}
        </text>
      </svg>
    </div>
  </div>
</template>

<style scoped>
.stats-panel { display: flex; flex-direction: column; gap: 16px; }
.stats-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.range-chips { display: inline-flex; background: #f2f4f7; border-radius: 9px; padding: 3px; gap: 2px; }
.chip-btn { border: none; background: none; padding: 6px 14px; border-radius: 7px; font-size: 13px; color: #475467; cursor: pointer; transition: background .15s, color .15s, box-shadow .15s; }
.chip-btn:hover { color: #2563eb; }
.chip-btn.active { background: #fff; color: #2563eb; font-weight: 600; box-shadow: 0 1px 2px rgba(16, 24, 40, .12); }
.lang-filter { display: inline-flex; align-items: center; gap: 8px; }
.lang-filter select { height: 32px; padding: 0 10px; border: 1px solid #d0d5dd; border-radius: 8px; background: #fff; font-size: 13px; color: #344054; cursor: pointer; outline: none; }
.lang-filter select:focus { border-color: #2563eb; box-shadow: 0 0 0 3px rgba(37, 99, 235, .12); }
.card { background: #fff; border: 1px solid #eaecf0; border-radius: 14px; padding: 20px 22px; box-shadow: 0 1px 3px rgba(16, 24, 40, .06); }
.card-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; }
.card-title { margin: 0; font-size: 16px; color: #101828; }
.text-muted { color: #98a2b3; }
.text-xs { font-size: 12px; }
.empty-tip { color: #98a2b3; font-size: 13px; text-align: center; padding: 20px 0; }

/* 热力图 */
.heatmap-summary { display: flex; flex-wrap: wrap; align-items: center; gap: 18px; margin-bottom: 14px; font-size: 13px; color: #475467; }
.heatmap-summary b { color: #101828; font-size: 15px; }
.heatmap-hint { margin-left: auto; color: #98a2b3; font-size: 12px; }
.heatmap-scroll { overflow-x: auto; padding-bottom: 6px; }
.heatmap { display: flex; gap: 6px; min-width: max-content; }
.weekday-col { display: grid; grid-template-rows: repeat(7, 11px); gap: 3px; padding-top: 16px; }
.weekday { font-size: 10px; color: #98a2b3; line-height: 11px; }
.heatmap-main { display: flex; flex-direction: column; gap: 4px; }
.months { display: flex; gap: 3px; height: 12px; }
.month { width: 11px; font-size: 10px; color: #98a2b3; white-space: nowrap; overflow: visible; }
.weeks { display: flex; gap: 3px; }
.week { display: grid; grid-template-rows: repeat(7, 11px); gap: 3px; }
.cell { width: 11px; height: 11px; border-radius: 2px; cursor: pointer; transition: transform .1s; }
.cell:hover { transform: scale(1.25); outline: 1px solid #94a3b8; }
.heatmap-legend { display: flex; justify-content: flex-end; align-items: center; gap: 4px; margin-top: 10px; }
.legend-cell { width: 11px; height: 11px; border-radius: 2px; display: inline-block; }

/* 图表 */
.chart-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card.wide { grid-column: 1 / -1; }
@media (max-width: 760px) { .chart-grid { grid-template-columns: 1fr; } .chart-card.wide { grid-column: auto; } }
.donut-wrap { display: flex; align-items: center; gap: 18px; flex-wrap: wrap; }
.donut-num { font-size: 24px; font-weight: 800; fill: #101828; }
.donut-sub { font-size: 12px; fill: #98a2b3; }
.legend-list { list-style: none; margin: 0; padding: 0; flex: 1; min-width: 150px; }
.legend-list li { display: flex; align-items: center; gap: 8px; padding: 5px 0; font-size: 13px; color: #475467; }
.legend-dot { width: 9px; height: 9px; border-radius: 50%; }
.legend-name { flex: 1; }
.legend-val { color: #101828; font-weight: 600; font-size: 12px; }

.bar-list, .cat-list { display: flex; flex-direction: column; gap: 10px; }
.bar-row, .cat-row { display: flex; align-items: center; gap: 10px; font-size: 12px; color: #475467; }
.bar-name { width: 58px; flex-shrink: 0; }
.cat-name { width: 108px; flex-shrink: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar-track { position: relative; flex: 1; height: 10px; background: #f2f4f7; border-radius: 5px; overflow: hidden; }
.bar-fill { height: 100%; background: #93c5fd; border-radius: 5px; }
.bar-inner { position: absolute; left: 0; top: 0; height: 100%; background: #2563eb; border-radius: 5px; }
.bar-val { width: 52px; text-align: right; color: #101828; font-weight: 600; flex-shrink: 0; }

.trend-legend { display: flex; align-items: center; gap: 4px; font-size: 12px; color: #667085; }
.trend-svg { width: 100%; height: 160px; }
.axis-label { font-size: 10px; fill: #98a2b3; }
</style>
