<template>
  <div ref="chartRef" style="width: 100%; height: 300px"></div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useMonitoringStore } from '../../stores/monitoring'
import { useChart } from '../../composables/useCharts'

const chartRef = ref<HTMLElement | null>(null)
const { setOption } = useChart(chartRef)
const store = useMonitoringStore()

watch(() => store.timeSeries, (data) => {
  if (!data.length) return
  setOption({
    title: { text: 'Traffic Volume', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: data.map(p => new Date(p.timestamp * 1000).toLocaleTimeString()),
      axisLabel: { rotate: 45, fontSize: 10 },
    },
    yAxis: { type: 'value', name: 'Requests' },
    series: [
      {
        name: 'Requests',
        type: 'line',
        data: data.map(p => p.requests),
        smooth: true,
        areaStyle: { opacity: 0.3 },
        itemStyle: { color: '#409eff' },
      },
    ],
    grid: { left: 60, right: 20, bottom: 60, top: 50 },
  })
}, { deep: true })
</script>
