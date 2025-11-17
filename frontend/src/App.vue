<template>
  <div class="app-container">
    <div class="main-container">
      <!-- Заголовок приложения -->
      <div class="app-title">
        <h1>Weather Service</h1>
      </div>

      <!-- Поисковая строка в стиле Яндекса -->
      <div class="search-container">
        <div class="search-wrapper">
          <el-input
            v-model="searchQuery"
            placeholder="Введите название города..."
            size="large"
            clearable
            @keyup.enter="handleSearch"
            @clear="handleClear"
            class="search-input"
          >
            <template #prefix>
              <el-icon class="search-icon"><Search /></el-icon>
            </template>
          </el-input>
          <el-button
            :loading="isLoading"
            type="primary"
            size="large"
            @click="handleSearch"
            class="search-button"
          >
            Найти
          </el-button>
        </div>
      </div>

      <!-- Меню вкладок -->
      <div class="tabs-container">
        <el-menu
          :default-active="activeTab"
          mode="horizontal"
          @select="handleTabChange"
          class="tabs-menu"
        >
          <el-menu-item index="weather">
            <el-icon><Sunny /></el-icon>
            <span>Погода</span>
          </el-menu-item>
          <el-menu-item index="history">
            <el-icon><Clock /></el-icon>
            <span>История</span>
          </el-menu-item>
        </el-menu>
      </div>

      <!-- Контент -->
      <div class="content-container" :class="{ 'content-grid': hasWeather }">
        <!-- Панель погоды -->
        <transition name="panel-switch">
          <WeatherPanel
            v-if="activeTab === 'weather' && hasWeather"
            :weather="currentWeather"
            class="weather-panel"
            key="weather-panel"
          />
          <div
            v-else-if="activeTab === 'weather' && weatherError"
            class="status-card error-card"
            key="weather-error"
          >
            <el-result icon="warning" title="Не удалось загрузить погоду" :sub-title="weatherError">
              <template #extra>
                <el-button type="primary" :loading="isLoading" @click="handleSearch">Попробовать снова</el-button>
              </template>
            </el-result>
          </div>
          <div
            v-else-if="activeTab === 'weather' && !hasWeather && !isLoading"
            class="status-card empty-card"
            key="weather-placeholder"
          >
            <el-result icon="sunny" title="Введите город" sub-title="Мы покажем актуальную погоду и историю запросов" />
          </div>
        </transition>

        <!-- Панель истории -->
        <transition name="panel-switch">
          <HistoryPanel
            v-if="activeTab === 'history'"
            :history="history"
            :loading="historyLoading"
            :count="historyCount"
            @select-item="handleSelectHistoryItem"
            @export-csv="handleExportCSV"
            @clear-history="handleClearHistory"
            class="history-panel"
            :class="{ 'history-panel-expanded': activeTab === 'history' }"
            key="history-panel"
          />
          <div
            v-else-if="activeTab === 'history' && historyError"
            class="status-card error-card"
            key="history-error"
          >
            <el-result icon="warning" title="История недоступна" :sub-title="historyError">
              <template #extra>
                <el-button type="primary" :loading="historyLoading" @click="weatherStore.fetchHistory()">
                  Повторить попытку
                </el-button>
              </template>
            </el-result>
          </div>
        </transition>

        <!-- История под панелью погоды (полупрозрачная) -->
        <transition name="fade-slide">
          <HistoryPanel
            v-if="activeTab === 'weather' && hasHistory"
            :history="history"
            :loading="historyLoading"
            :count="historyCount"
            @select-item="handleSelectHistoryItem"
            @clear-history="handleClearHistory"
            class="history-panel history-panel-mini"
            :compact="true"
          />
        </transition>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useWeatherStore } from './stores/weather'
import { Search, Sunny, Clock } from '@element-plus/icons-vue'
import WeatherPanel from './components/WeatherPanel.vue'
import HistoryPanel from './components/HistoryPanel.vue'

const weatherStore = useWeatherStore()

const searchQuery = computed({
  get: () => weatherStore.searchQuery,
  set: (value) => weatherStore.setSearchQuery(value),
})

const activeTab = computed(() => weatherStore.activeTab)
const currentWeather = computed(() => weatherStore.currentWeather)
const history = computed(() => weatherStore.history)
const historyLoading = computed(() => weatherStore.historyLoading)
const historyCount = computed(() => weatherStore.historyCount)
const isLoading = computed(() => weatherStore.loading)
const hasWeather = computed(() => weatherStore.hasWeather)
const hasHistory = computed(() => weatherStore.hasHistory)
const weatherError = computed(() => weatherStore.weatherError)
const historyError = computed(() => weatherStore.historyError)

const handleSearch = async () => {
  if (!searchQuery.value || !searchQuery.value.trim()) {
    return
  }

  if (activeTab.value === 'weather') {
    await weatherStore.fetchWeather(searchQuery.value)
  } else {
    await weatherStore.searchInHistory(searchQuery.value)
  }
}

const handleClear = () => {
  weatherStore.setSearchQuery('')
}

const handleTabChange = (tab) => {
  weatherStore.setActiveTab(tab)
  if (tab === 'history') {
    weatherStore.fetchHistory()
  }
}

const handleSelectHistoryItem = (item) => {
  weatherStore.selectHistoryItem(item)
}

const handleExportCSV = () => {
  weatherStore.exportHistoryToCSV()
}

const handleClearHistory = async () => {
  await weatherStore.clearHistory()
}

onMounted(() => {
  // Загружаем историю при монтировании
  weatherStore.fetchHistory()
})
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f0f4ff 0%, #ffffff 40%, #f7fbff 100%);
  padding: 0 0 60px;
  display: flex;
  justify-content: center;
  align-items: flex-start;
}

.main-container {
  width: 100%;
  max-width: 1600px;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 30px;
  padding: 60px 40px 0;
}

.app-title {
  margin-bottom: 20px;
}

.app-title h1 {
  color: #1a1a1a;
  font-size: 3.5rem;
  font-weight: 300;
  margin: 0;
  letter-spacing: -1px;
  text-align: center;
}

.search-container {
  width: 100%;
  max-width: 900px;
  margin: 0 auto 20px;
}

.search-wrapper {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 16px;
  background: transparent;
}

.search-input {
  flex: 1;
  min-width: 260px;
  border: none;
  box-shadow: none;
}

.search-input :deep(.el-input__wrapper) {
  padding: 12px 16px;
  font-size: 16px;
  height: 52px;
  border-radius: 8px;
}

.search-input :deep(.el-input__inner) {
  font-size: 16px;
  color: #1a1a1a;
}

.search-icon {
  color: #909399;
  font-size: 20px;
}

.search-button {
  padding: 0 34px;
  height: 52px;
  min-width: 140px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 auto;
}

.tabs-container {
  width: 100%;
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  justify-content: center;
}

.tabs-menu {
  width: 100%;
  background: transparent;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-around;
  padding: 0;
}

.tabs-menu :deep(.el-menu-item) {
  flex: 1;
  max-width: calc(100% / 3);
  display: flex;
  justify-content: center;
  border-bottom: 2px solid transparent;
  color: #606266;
  font-size: 15px;
  padding: 0 24px;
  height: 52px;
  line-height: 52px;
}

.tabs-menu :deep(.el-menu-item:hover) {
  color: #409eff;
  background: transparent;
}

.tabs-menu :deep(.el-menu-item.is-active) {
  color: #409eff;
  border-bottom-color: #409eff;
  background: transparent;
}

.content-container {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
  align-items: start;
  gap: 32px;
}

@media (min-width: 1200px) {
  .content-grid {
    grid-template-columns: minmax(520px, 2fr) minmax(360px, 1fr);
  }
}

.content-grid .weather-panel {
  grid-column: 1 / -1;
}

.content-grid .history-panel.history-panel-expanded {
  grid-column: 1 / -1;
}

.status-card {
  width: 100%;
  background: #ffffff;
  border: 1px dashed #dcdfe6;
  border-radius: 12px;
  padding: 32px 24px;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 320px;
  animation: fadeIn 0.3s ease;
}

.error-card {
  border-color: rgba(245, 108, 108, 0.5);
  box-shadow: 0 12px 30px rgba(245, 108, 108, 0.1);
}

.empty-card {
  border-color: rgba(64, 158, 255, 0.4);
  box-shadow: 0 12px 30px rgba(64, 158, 255, 0.1);
}

.status-card :deep(.el-result__title) {
  font-size: 1.5rem;
  font-weight: 500;
  color: #1a1a1a;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.weather-panel,
.history-panel {
  width: 100%;
}

.history-panel {
  transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.history-panel-mini {
  opacity: 0.85;
  max-height: 400px;
  overflow-y: auto;
}

.content-grid .history-panel-mini {
  grid-column: 1 / -1;
}

@media (max-width: 640px) {
  .search-wrapper {
    flex-direction: column;
    align-items: stretch;
  }

  .search-button {
    width: 100%;
  }

  .tabs-menu {
    flex-direction: column;
    align-items: stretch;
  }

  .tabs-menu :deep(.el-menu-item) {
    max-width: none;
  }
}

.history-panel-expanded {
  opacity: 1;
  max-height: none;
}

/* Анимации */
.panel-switch-enter-active,
.panel-switch-leave-active {
  transition:
    opacity 0.45s cubic-bezier(0.4, 0, 0.2, 1),
    transform 0.45s cubic-bezier(0.4, 0, 0.2, 1);
}

.panel-switch-enter-from,
.panel-switch-leave-to {
  opacity: 0;
  transform: translateY(30px) scale(0.98);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition:
    opacity 0.35s ease,
    transform 0.35s ease;
}

.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(16px);
}
</style>
