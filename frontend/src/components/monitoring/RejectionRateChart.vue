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
  const rejectionRates = data.map(p => {
    const total = p.requests + p.rejections
    return total > 0 ? ((p.rejections / total) * 100).toFixed(1) : 0
  })

  setOption({
    title: { text: 'Rejection Rate', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'axis', formatter: '{b}<br/>{a}: {c}%' },
    xAxis: {
      type: 'category',
      data: data.map(p => new Date(p.timestamp * 1000).toLocaleTimeString()),
      axisLabel: { rotate: 45, fontSize: 10 },
    },
    yAxis: { type: 'value', name: '%', max: 100 },
    series: [
      {
        name: 'Rejection Rate',
        type: 'line',
        data: rejectionRates,
        smooth: true,
        areaStyle: { opacity: 0.4, color: '#f56c6c' },
        itemStyle: { color: '#f56c6c' },
      },
    ],
    grid: { left: 60, right: 20, bottom: 60, top: 50 },
  })
}, { deep: true })
</script>
