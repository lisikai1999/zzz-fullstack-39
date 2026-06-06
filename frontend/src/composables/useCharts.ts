import { ref, shallowRef, onMounted, onUnmounted, type Ref } from 'vue'
import * as echarts from 'echarts'

export function useChart(container: Ref<HTMLElement | null>) {
  const chart = shallowRef<echarts.ECharts | null>(null)

  onMounted(() => {
    if (container.value) {
      chart.value = echarts.init(container.value)
      window.addEventListener('resize', handleResize)
    }
  })

  onUnmounted(() => {
    chart.value?.dispose()
    window.removeEventListener('resize', handleResize)
  })

  function handleResize() {
    chart.value?.resize()
  }

  function setOption(option: echarts.EChartsOption) {
    chart.value?.setOption(option)
  }

  return { chart, setOption }
}
