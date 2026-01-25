import { ref } from 'vue'
import { importAPI } from '../../api'

export function useImport() {
  const analyzing = ref(false)
  const importing = ref(false)

  const analyze = async (file) => {
    analyzing.value = true
    try {
      return await importAPI.analyze(file)
    } finally {
      analyzing.value = false
    }
  }

  const confirm = async (file, changes) => {
    importing.value = true
    try {
      return await importAPI.confirm(file, changes)
    } finally {
      importing.value = false
    }
  }

  return {
    analyzing,
    importing,
    analyze,
    confirm
  }
}
