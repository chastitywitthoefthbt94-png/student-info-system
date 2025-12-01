import axios from 'axios'

// 创建axios实例
const apiClient = axios.create({
  baseURL: 'http://127.0.0.1:8000/api', // 后端API基础URL
  timeout: 10000, // 请求超时时间
  headers: {
    'Content-Type': 'application/json'
  }
})

// 获取所有学生
export const getStudents = async () => {
  try {
    const response = await apiClient.get('/students')
    return response.data
  } catch (error) {
    console.error('获取学生列表失败:', error)
    throw error
  }
}

// 添加学生
export const addStudent = async (studentData) => {
  try {
    const response = await apiClient.post('/students', studentData)
    return response.data
  } catch (error) {
    console.error('添加学生失败:', error)
    throw error
  }
}

// 更新学生
export const updateStudent = async (studentId, studentData) => {
  try {
    const response = await apiClient.put(`/students/${studentId}`, studentData)
    return response.data
  } catch (error) {
    console.error('更新学生失败:', error)
    throw error
  }
}

// 删除学生
export const deleteStudent = async (studentId) => {
  try {
    const response = await apiClient.delete(`/students/${studentId}`)
    return response.data
  } catch (error) {
    console.error('删除学生失败:', error)
    throw error
  }
}

// 默认导出（可选）
export default {
  getStudents,
  addStudent,
  updateStudent,
  deleteStudent
}