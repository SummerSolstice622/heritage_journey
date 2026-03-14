<template>
  <div>
    <!-- 列表视图 -->
    <div v-if="viewMode === 'list'">
      <div v-if="loading" class="loading">
        <div class="spinner"></div>
        <p>加载中...</p>
      </div>

      <div v-else-if="sites.length === 0" class="empty-state">
        <h3>未找到遗产</h3>
        <p>请尝试调整过滤条件</p>
      </div>

      <div v-else class="grid grid-3">
        <SiteCard
          v-for="site in sites"
          :key="site.unique_number"
          :site="site"
          :description-lines="descriptionLines"
          @toggle-visit="$emit('toggle-visit', site)"
          @edit-visit-date="$emit('edit-visit-date', site)"
        />
      </div>
    </div>

    <!-- 地图视图 -->
    <div v-else class="map-container">
      <div ref="mapContainer" class="map"></div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import SiteCard from './SiteCard.vue'

export default {
  name: 'SiteView',
  components: { SiteCard },
  props: {
    sites: { type: Array, default: () => [] },
    loading: { type: Boolean, default: false },
    viewMode: { type: String, default: 'list' },
    descriptionLines: { type: Number, default: 3 }
  },
  emits: ['toggle-visit', 'edit-visit-date'],
  setup(props) {
    const mapContainer = ref(null)
    let map = null

    // 初始化地图
    const initMap = () => {
      if (!mapContainer.value) return

      if (map) {
        map.remove()
      }

      map = L.map(mapContainer.value).setView([20, 0], 2)

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
      }).addTo(map)

      addSiteMarkers()
    }

    // 添加遗产标记到地图
    const addSiteMarkers = () => {
      if (!map) return

      map.eachLayer((layer) => {
        if (layer instanceof L.Marker) {
          map.removeLayer(layer)
        }
      })

      props.sites.forEach(site => {
        if (site.longitude && site.latitude) {
          const marker = L.marker([site.latitude, site.longitude])
            .addTo(map)
            .bindPopup(`
              <div style="min-width: 200px;">
                <h4 style="margin: 0 0 8px; font-weight: bold;">${site.name_zh || site.name_en}</h4>
                <p style="margin: 0 0 4px; font-size: 12px;">${site.country_zh || site.country_en}</p>
                <p style="margin: 0; font-size: 12px;">${site.category === 'C' ? '文化遗产' : site.category === 'N' ? '自然遗产' : '混合遗产'} | ${site.date_inscribed}</p>
                ${site.visit_date ? `<p style="margin: 8px 0 0; color: green; font-size: 12px;">✓ 已到访: ${site.visit_date}</p>` : ''}
              </div>
            `)
        }
      })
    }

    // 监听视图模式变化
    watch(() => props.viewMode, (mode) => {
      if (mode === 'map') {
        nextTick(() => {
          initMap()
        })
      }
    })

    // 监听站点数据变化（地图模式下需要更新标记）
    watch(() => props.sites, () => {
      if (props.viewMode === 'map' && map) {
        // 清除现有标记
        map.eachLayer((layer) => {
          if (layer instanceof L.Marker) {
            map.removeLayer(layer)
          }
        })
        // 重新添加标记
        addSiteMarkers()
      }
    })

    // 组件卸载时销毁地图
    onUnmounted(() => {
      if (map) {
        map.remove()
        map = null
      }
    })

    return {
      mapContainer,
      initMap
    }
  }
}
</script>

<style scoped>
.map-container {
  height: 600px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.map {
  height: 100%;
  width: 100%;
  z-index: 1;
}

/* 确保 Leaflet 弹窗样式正确 */
:deep(.leaflet-popup-content-wrapper) {
  border-radius: 8px;
}

:deep(.leaflet-popup-content) {
  margin: 12px 16px;
}
</style>
