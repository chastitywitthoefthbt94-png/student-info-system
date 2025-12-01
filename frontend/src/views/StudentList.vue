<template>
  <div class="student-list-container">
    <h1>学生信息管理</h1>
    
    <!-- 错误提示 -->
    <div v-if="error" class="error-message">
      {{ error }}
    </div>
    
    <!-- 简单的工具栏 -->
    <div class="toolbar">
      <button @click="showAddForm = !showAddForm">添加学生</button>
      <button @click="loadStudents">刷新数据</button>
      <input 
        v-model="searchQuery" 
        placeholder="搜索姓名、学号或班级"
        class="search-input"
      />
    </div>
    
    <!-- 简单的添加表单 -->
    <div v-if="showAddForm" class="add-form">
      <h3>添加学生</h3>
      <div class="form-fields">
        <label>姓名: <input v-model="newStudent.name" /></label>
        <label>学号: <input v-model="newStudent.student_id" /></label>
        <label>年龄: <input v-model.number="newStudent.age" type="number" /></label>
        <label>性别: <input v-model="newStudent.gender" /></label>
        <label>班级: <input v-model="newStudent.class_name" /></label>
        <label>分数: <input v-model.number="newStudent.score" type="number" step="0.1" /></label>
      </div>
      <div class="form-actions">
        <button @click="handleAddStudent">确定</button>
        <button @click="showAddForm = false">取消</button>
      </div>
    </div>

    <!-- 编辑弹框（模态对话框） -->
    <div v-if="showEditForm" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>编辑学生</h3>
          <button class="modal-close" @click="showEditForm = false">&times;</button>
        </div>
        <div class="modal-body">
          <div class="form-fields">
            <label>姓名: <input v-model="editingStudent.name" /></label>
            <label>学号: <input v-model="editingStudent.student_id" /></label>
            <label>年龄: <input v-model.number="editingStudent.age" type="number" /></label>
            <label>性别: <input v-model="editingStudent.gender" /></label>
            <label>班级: <input v-model="editingStudent.class_name" /></label>
            <label>分数: <input v-model.number="editingStudent.score" type="number" step="0.1" /></label>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="handleUpdateStudent">更新</button>
          <button @click="showEditForm = false">取消</button>
        </div>
      </div>
    </div>

    <!-- 简单的学生列表 -->
    <div class="student-list">
      <h3>学生列表</h3>
      <div v-if="loading" class="loading">加载中...</div>
      <table border="1" width="100%">
        <thead>
          <tr>
            <th>ID</th>
            <th>姓名</th>
            <th>学号</th>
            <th>年龄</th>
            <th>性别</th>
            <th>班级</th>
            <th>分数</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="student in filteredStudents" :key="student.id">
            <td>{{ student.id }}</td>
            <td>{{ student.name }}</td>
            <td>{{ student.student_id }}</td>
            <td>{{ student.age || '-' }}</td>
            <td>{{ student.gender || '-' }}</td>
            <td>{{ student.class_name || '-' }}</td>
            <td>{{ student.score || '-' }}</td>
            <td>
              <button @click="handleEditStudent(student)">编辑</button>
              <button @click="confirmDelete(student.id)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { getStudents, addStudent, updateStudent, deleteStudent } from '../api/studentService.js'

export default {
  name: 'StudentList',
  setup() {
    const students = ref([]) // 空数组初始化
    const searchQuery = ref('')
    const showAddForm = ref(false)
    const showEditForm = ref(false)
    const loading = ref(false)
    const error = ref('')
    const newStudent = ref({
      name: '',
      student_id: '',
      age: null,
      gender: '',
      class_name: '',
      score: null
    })
    const editingStudent = ref({
      id: null,
      name: '',
      student_id: '',
      age: null,
      gender: '',
      class_name: '',
      score: null
    })
    
    // 加载学生列表
    const loadStudents = async () => {
      loading.value = true
      error.value = ''
      try {
        const data = await getStudents()
        students.value = data
      } catch (err) {
        console.error('加载学生列表失败:', err)
        error.value = '加载数据失败，请确保后端服务正在运行\n(请在backend目录执行: python main.py)'
        // 移除模拟数据，当API调用失败时列表为空
        students.value = []
      } finally {
        loading.value = false
      }
    }

    // 组件挂载时加载数据
    onMounted(() => {
      loadStudents()
    })

    // 添加学生
    const handleAddStudent = async () => {
      try {
        const result = await addStudent(newStudent.value)
        students.value.push(result)
        showAddForm.value = false
        // 重置表单
        newStudent.value = {
          name: '',
          student_id: '',
          age: null,
          gender: '',
          class_name: '',
          score: null
        }
        alert('添加成功')
      } catch (error) {
        console.error('添加学生失败:', error)
        alert('添加学生失败，请检查输入信息')
      }
    }

    // 编辑学生
    const handleEditStudent = (student) => {
      // 填充编辑表单数据
      editingStudent.value = {
        id: student.id,
        name: student.name,
        student_id: student.student_id,
        age: student.age,
        gender: student.gender,
        class_name: student.class_name,
        score: student.score
      }
      showEditForm.value = true
      showAddForm.value = false // 关闭添加表单
    }

    // 更新学生
    const handleUpdateStudent = async () => {
      try {
        const result = await updateStudent(editingStudent.value.id, editingStudent.value)
        // 更新本地数据
        const index = students.value.findIndex(s => s.id === editingStudent.value.id)
        if (index !== -1) {
          students.value[index] = result
        }
        showEditForm.value = false
        alert('更新成功')
      } catch (error) {
        console.error('更新学生失败:', error)
        alert('更新学生失败，请检查输入信息')
      }
    }

    // 确认删除
    const confirmDelete = async (id) => {
      if (confirm('确定要删除该学生吗？')) {
        try {
          await deleteStudent(id)
          students.value = students.value.filter(student => student.id !== id)
          alert('删除成功')
        } catch (error) {
          console.error('删除学生失败:', error)
          alert('删除学生失败')
        }
      }
    }

    // 过滤学生列表
    const filteredStudents = computed(() => {
      if (!searchQuery.value) return students.value
      const query = searchQuery.value.toLowerCase()
      return students.value.filter(student => 
        student.name?.toLowerCase().includes(query) ||
        student.student_id?.toLowerCase().includes(query) ||
        student.class_name?.toLowerCase().includes(query)
      )
    })

    return {
      students,
      searchQuery,
      showAddForm,
      showEditForm,
      newStudent,
      editingStudent,
      handleEditStudent,
      handleAddStudent,
      handleUpdateStudent,
      confirmDelete,
      filteredStudents
    }
  }
}
</script>

<style scoped>
.student-list-container {
  padding: 20px;
}

.toolbar {
  margin-bottom: 20px;
}

.search-input {
  margin-left: 20px;
  width: 200px;
}

.add-form {
  margin-bottom: 20px;
  padding: 10px;
  border: 1px solid #ddd;
}

.form-fields {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 10px;
}

.form-fields label {
  display: flex;
  flex-direction: column;
  margin-right: 15px;
}

.form-fields input {
  width: 150px;
  padding: 5px;
  margin-top: 5px;
}

.form-actions {
  margin-top: 10px;
}

.student-list {
  margin-top: 20px;
}

table {
  border-collapse: collapse;
}

table th, table td {
  padding: 8px;
  text-align: left;
  border: 1px solid #ddd;
}

button {
  margin-right: 10px;
  padding: 5px 10px;
  cursor: pointer;
}

.error-message {
  background-color: #ffebee;
  color: #c62828;
  padding: 10px;
  margin-bottom: 15px;
  border-radius: 4px;
  border-left: 4px solid #c62828;
}

.loading {
  text-align: center;
  padding: 20px;
  color: #666;
  font-style: italic;
}

/* 模态对话框样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: flex-end;
  align-items: stretch;
  z-index: 1000;
}

.modal-content {
  background-color: white;
  padding: 20px;
  box-shadow: -4px 0 12px rgba(0, 0, 0, 0.15);
  width: 700px;
  max-height: 100vh;
  overflow-y: auto;
  animation: slideIn 0.3s ease-out;
}
@keyframes slideIn {
  from {
    transform: translateX(100%);
  }
  to {
    transform: translateX(0);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  border-bottom: 1px solid #eee;
}

.modal-header h3 {
  margin: 0;
}

.modal-close {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #666;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.modal-close:hover {
  background-color: #f5f5f5;
}

.modal-body {
  padding: 20px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  padding: 15px 20px;
  border-top: 1px solid #eee;
  gap: 10px;
}
</style>