<template>
  <el-card class="history-card" shadow="never" :class="{ 'compact-mode': compact }">
    <template #header>
      <div class="card-header">
        <div>
          <h3>История запросов</h3>
          <p v-if="!compact" class="history-count">Всего записей: {{ count }}</p>
        </div>
        <div v-if="!compact" class="header-actions">
          <el-button
            type="primary"
            :icon="Download"
            @click="$emit('export-csv')"
            plain
            title="Экспорт в CSV"
          >
            Экспорт CSV
          </el-button>
          <el-button
            type="danger"
            :icon="Delete"
            plain
            title="Очистить историю"
            @click="$emit('clear-history')"
          >
            Очистить
          </el-button>
        </div>
      </div>
    </template>

    <div v-loading="loading" class="history-content">
      <div v-if="!loading && history.length === 0" class="empty-state">
        <el-empty description="История пуста" :image-size="100" />
      </div>

      <div v-else class="history-list">
        <transition-group name="list" tag="div">
          <div
            v-for="item in history"
            :key="item.id"
            class="history-item"
            @click="handleItemClick(item)"
            :class="{ 'compact-item': compact }"
          >
            <div class="item-main">
              <div class="item-city">
                <el-icon><Location /></el-icon>
                <strong>{{ item.city }}</strong>
              </div>
              <div class="item-temp">
                {{ Math.round(item.weather.temperature) }}°{{ item.unit }}
              </div>
            </div>
            <div class="item-details">
              <div class="item-description">{{ item.weather.description }}</div>
              <div class="item-meta">
                <span class="item-date">{{ formatDate(item.requested_at) }}</span>
                <el-tag v-if="item.served_from_cache" type="info" size="small">
                  Кэш
                </el-tag>
              </div>
            </div>
          </div>
        </transition-group>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { Download, Location, Delete } from '@element-plus/icons-vue'

const props = defineProps({
  history: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
  count: {
    type: Number,
    default: 0,
  },
  compact: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['select-item', 'export-csv', 'clear-history'])

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('ru-RU', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const handleItemClick = (item) => {
  emit('select-item', item)
}
</script>

<style scoped>
.history-card {
  background: #ffffff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.history-card :deep(.el-card__header) {
  border-bottom: 1px solid #e4e7ed;
  padding: 20px 24px;
  background: #fafafa;
}

.history-card :deep(.el-card__body) {
  padding: 24px;
}

.compact-mode {
  background: #fafafa;
}

.compact-mode :deep(.el-card__header) {
  background: #f5f5f5;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.card-header h3 {
  margin: 0;
  font-size: 1.3rem;
  color: #1a1a1a;
  font-weight: 500;
}

.history-count {
  margin: 5px 0 0 0;
  color: #909399;
  font-size: 0.9rem;
}

.history-content {
  min-height: 100px;
}

.empty-state {
  padding: 40px 0;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.history-item {
  padding: 16px 20px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  background: #ffffff;
}

.history-item:hover {
  background: #f5f7fa;
  border-color: #409eff;
  transform: translateX(4px);
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}

.compact-item {
  padding: 12px 16px;
  font-size: 0.9rem;
}

.compact-item .item-main {
  margin-bottom: 8px;
}

.item-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.item-city {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #1a1a1a;
  font-size: 1.1rem;
}

.item-city .el-icon {
  color: #409eff;
}

.item-temp {
  font-size: 1.5rem;
  font-weight: 500;
  color: #409eff;
}

.item-details {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.item-description {
  color: #606266;
  font-size: 0.95rem;
  text-transform: capitalize;
}

.item-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 0.85rem;
  color: #909399;
}

.item-date {
  flex: 1;
}

/* Анимации для списка */
.list-enter-active,
.list-leave-active {
  transition: all 0.3s ease;
}

.list-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

.list-leave-to {
  opacity: 0;
  transform: translateX(20px);
}

.list-move {
  transition: transform 0.3s ease;
}
</style>
