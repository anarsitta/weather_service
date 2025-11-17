<template>
  <el-card class="weather-card" shadow="never">
    <template #header>
      <div class="card-header">
        <div>
          <h2>{{ weather.city }}</h2>
          <p class="timestamp">
            {{ formatDate(weather.requested_at) }}
            <el-tag v-if="weather.served_from_cache" type="info" size="small" class="cache-tag">
              Кэш
            </el-tag>
          </p>
        </div>
        <el-icon class="weather-icon" :size="70">
          <Sunny v-if="isSunny" />
          <Cloudy v-else-if="isCloudy" />
          <HotWater v-else />
        </el-icon>
      </div>
    </template>

    <div class="weather-content">
      <div class="temperature-section">
        <div class="temperature">
          {{ Math.round(weather.weather.temperature) }}°
          <span class="unit">{{ weather.unit }}</span>
        </div>
        <div class="description">{{ weather.weather.description }}</div>
      </div>

      <el-divider />

      <div class="weather-details" v-if="weather.weather.raw">
        <div class="detail-item" v-if="weather.weather.raw.humidity">
          <el-icon><HotWater /></el-icon>
          <span>Влажность: {{ weather.weather.raw.humidity }}%</span>
        </div>
        <div class="detail-item" v-if="weather.weather.raw.wind_speed">
          <el-icon><WindPower /></el-icon>
          <span>Скорость ветра: {{ weather.weather.raw.wind_speed }} м/с</span>
        </div>
        <div class="detail-item" v-if="weather.weather.raw.pressure">
          <el-icon><Operation /></el-icon>
          <span>Давление: {{ weather.weather.raw.pressure }} гПа</span>
        </div>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'
import { Sunny, Cloudy, HotWater, WindPower, Operation } from '@element-plus/icons-vue'

const props = defineProps({
  weather: {
    type: Object,
    required: true,
  },
})

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('ru-RU', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const isSunny = computed(() => {
  const desc = props.weather?.weather?.description?.toLowerCase() || ''
  return desc.includes('ясно') || desc.includes('солнечно') || desc.includes('clear')
})

const isCloudy = computed(() => {
  const desc = props.weather?.weather?.description?.toLowerCase() || ''
  return desc.includes('облачно') || desc.includes('туман') || desc.includes('cloud')
})
</script>

<style scoped>
.weather-card {
  background: #ffffff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  animation: slideIn 0.4s ease-out;
}

.weather-card :deep(.el-card__header) {
  border-bottom: 1px solid #e4e7ed;
  padding: 20px 24px;
  background: #fafafa;
}

.weather-card :deep(.el-card__body) {
  padding: 24px;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
  font-size: 1.8rem;
  color: #1a1a1a;
  font-weight: 500;
}

.timestamp {
  margin: 8px 0 0 0;
  color: #909399;
  font-size: 0.9rem;
  display: flex;
  align-items: center;
  gap: 8px;
}

.cache-tag {
  margin-left: 8px;
}

.weather-icon {
  color: #409eff;
}

.weather-content {
  padding: 0;
}

.temperature-section {
  text-align: center;
  margin: 20px 0 30px;
}

.temperature {
  font-size: 4.5rem;
  font-weight: 300;
  color: #1a1a1a;
  line-height: 1;
  margin-bottom: 12px;
}

.unit {
  font-size: 2.5rem;
  color: #909399;
  font-weight: 300;
}

.description {
  font-size: 1.3rem;
  color: #606266;
  text-transform: capitalize;
  margin-top: 12px;
  font-weight: 400;
}

.weather-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-top: 24px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #606266;
  font-size: 1rem;
  padding: 12px;
  background: #fafafa;
  border-radius: 6px;
}

.detail-item .el-icon {
  font-size: 1.3rem;
  color: #409eff;
}
</style>
