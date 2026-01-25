import { ref } from 'vue'
import { heritageAPI } from '../../api'

export function useVisit(onVisitChange) {
  const showDatePicker = ref(false)
  const showUnvisitConfirm = ref(false)
  const selectedSite = ref(null)

  // 打开日期选择器
  const openDatePicker = (site) => {
    selectedSite.value = site
    showDatePicker.value = true
  }

  // 打开取消确认弹窗
  const openUnvisitConfirm = (site) => {
    selectedSite.value = site
    showUnvisitConfirm.value = true
  }

  // 关闭日期选择器
  const closeDatePicker = () => {
    showDatePicker.value = false
    selectedSite.value = null
  }

  // 关闭取消确认弹窗
  const closeUnvisitConfirm = () => {
    showUnvisitConfirm.value = false
    selectedSite.value = null
  }

  // 确认访问
  const confirmVisit = async (date) => {
    if (!selectedSite.value || !date) return
    try {
      await heritageAPI.addVisit(selectedSite.value.unique_number, date)
      if (selectedSite.value) {
        selectedSite.value.visit_date = date
      }
      closeDatePicker()
      onVisitChange?.('add', selectedSite.value)
    } catch (error) {
      console.error('保存访问记录失败:', error)
    }
  }

  // 确认取消访问
  const confirmUnvisit = async () => {
    if (!selectedSite.value) return
    try {
      await heritageAPI.removeVisit(selectedSite.value.unique_number)
      if (selectedSite.value) {
        selectedSite.value.visit_date = null
      }
      closeUnvisitConfirm()
      onVisitChange?.('remove', selectedSite.value)
    } catch (error) {
      console.error('取消访问失败:', error)
    }
  }

  // 切换访问状态
  const toggleVisit = (site) => {
    if (site?.visit_date) {
      openUnvisitConfirm(site)
    } else {
      openDatePicker(site)
    }
  }

  return {
    showDatePicker,
    showUnvisitConfirm,
    selectedSite,
    openDatePicker,
    openUnvisitConfirm,
    closeDatePicker,
    closeUnvisitConfirm,
    confirmVisit,
    confirmUnvisit,
    toggleVisit
  }
}
