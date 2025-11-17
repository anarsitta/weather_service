import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'

const resolveApiBaseUrl = () => {
  if (import.meta.env?.VITE_API_BASE_URL) {
    return import.meta.env.VITE_API_BASE_URL
  }

  if (typeof window !== 'undefined') {
    const { hostname, protocol, port } = window.location
    if (port === '5173') {
      const devHost = hostname || 'localhost'
      return `${protocol}//${devHost}:8000/api/weather`
    }
  }

  return '/api/weather'
}

const API_BASE_URL = resolveApiBaseUrl().replace(/\/+$/, '')

export const useWeatherStore = defineStore('weather', () => {
  // State
  const currentWeather = ref(null)
  const history = ref([])
  const historyCount = ref(0)
  const loading = ref(false)
  const historyLoading = ref(false)
  const activeTab = ref('weather') // 'weather' or 'history'
  const searchQuery = ref('')
  const unit = ref('C')
  const weatherError = ref(null)
  const historyError = ref(null)

  // Computed
  const hasWeather = computed(() => currentWeather.value !== null)
  const hasHistory = computed(() => history.value.length > 0)

  // Actions
  async function fetchWeather(city, tempUnit = 'C') {
    if (!city || !city.trim()) {
      ElMessage.error('Пожалуйста, введите название города')
      return
    }

    loading.value = true
    weatherError.value = null
    try {
      const response = await fetch(`${API_BASE_URL}/fetch/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          city: city.trim(),
          unit: tempUnit,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        const errorCode = errorData?.error_code || errorData?.errorCode
        let errorMessage = errorData?.message || errorData?.detail || `Ошибка ${response.status}: ${response.statusText}`

        if (errorCode === 'CITY_NOT_FOUND' || response.status === 404) {
          errorMessage = 'Такого города не существует. Проверьте написание и попробуйте снова.'
        }

        throw new Error(errorMessage)
      }

      const data = await response.json()
      currentWeather.value = data
      unit.value = tempUnit
      weatherError.value = null
      
      // Обновляем историю после успешного запроса
      await fetchHistory()
      
      ElMessage.success(`Погода для ${data.city} успешно загружена`)
    } catch (error) {
      console.error('Error fetching weather:', error)
      ElMessage.error(error.message || 'Не удалось получить данные о погоде')
      currentWeather.value = null
      weatherError.value = error.message || 'Не удалось получить данные о погоде'
    } finally {
      loading.value = false
    }
  }

  async function fetchHistory(city = null, page = 1, pageSize = 10) {
    historyLoading.value = true
    historyError.value = null
    try {
      const params = new URLSearchParams({
        page: page.toString(),
        page_size: pageSize.toString(),
      })
      
      if (city && city.trim()) {
        params.append('city', city.trim())
      }

      const response = await fetch(`${API_BASE_URL}/history/?${params.toString()}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || `Ошибка ${response.status}: ${response.statusText}`)
      }

      const data = await response.json()
      history.value = data.results || []
      historyCount.value = data.count || 0
      historyError.value = null
    } catch (error) {
      console.error('Error fetching history:', error)
      ElMessage.error(error.message || 'Не удалось загрузить историю')
      history.value = []
      historyCount.value = 0
      historyError.value = error.message || 'Не удалось загрузить историю'
    } finally {
      historyLoading.value = false
    }
  }

  async function searchInHistory(query) {
    if (activeTab.value === 'history') {
      await fetchHistory(query)
    }
  }

  async function exportHistoryToCSV() {
    try {
      const params = new URLSearchParams()
      if (searchQuery.value && searchQuery.value.trim()) {
        params.append('city', searchQuery.value.trim())
      }

      const response = await fetch(`${API_BASE_URL}/history/export/?${params.toString()}`, {
        method: 'GET',
      })

      if (!response.ok) {
        throw new Error(`Ошибка ${response.status}: ${response.statusText}`)
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `weather_history_${new Date().toISOString().split('T')[0]}.csv`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      
      ElMessage.success('История успешно экспортирована в CSV')
    } catch (error) {
      console.error('Error exporting history:', error)
      ElMessage.error(error.message || 'Не удалось экспортировать историю')
    }
  }

  async function clearHistory() {
    try {
      const response = await fetch(`${API_BASE_URL}/history/clear/`, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.message || 'Не удалось очистить историю')
      }

      history.value = []
      historyCount.value = 0
      ElMessage.success('История очищена')
    } catch (error) {
      console.error('Error clearing history:', error)
      ElMessage.error(error.message || 'Не удалось очистить историю')
    }
  }

  function setActiveTab(tab) {
    activeTab.value = tab
  }

  function setSearchQuery(query) {
    searchQuery.value = query
  }

  function selectHistoryItem(item) {
    currentWeather.value = {
      city: item.city,
      unit: item.unit,
      requested_at: item.requested_at,
      served_from_cache: item.served_from_cache,
      weather: item.weather,
    }
    setActiveTab('weather')
  }

  return {
    // State
    currentWeather,
    history,
    historyCount,
    loading,
    historyLoading,
    activeTab,
    searchQuery,
    unit,
    weatherError,
    historyError,
    // Computed
    hasWeather,
    hasHistory,
    // Actions
    fetchWeather,
    fetchHistory,
    searchInHistory,
    exportHistoryToCSV,
    clearHistory,
    setActiveTab,
    setSearchQuery,
    selectHistoryItem,
  }
})

