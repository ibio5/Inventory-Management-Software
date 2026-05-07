<template>
  <div class="layout">
    <aside class="sidebar">
      <h2>Ingredientor</h2>

      <button @click="$router.push('/dashboard')">Dashboard</button>
      <button @click="$router.push('/inventory')">Inventory</button>
      <button class="active">Employees</button>

      <button class="logout" @click="logout">Logout</button>
    </aside>

    <main class="main">
      <div class="topbar">
        <div>
          <h1>Employees</h1>
          <p>Add managers and custom role employees</p>
        </div>

        <span class="role">{{ formatRole(user.role) }}</span>
      </div>

      <div v-if="!canManage" class="warning">
        Only owners and managers can manage employees.
      </div>

      <div v-else>
        <div class="form-card">
          <h2>Add Employee</h2>

          <div class="form">
            <input v-model="name" placeholder="Employee name" />
            <input v-model="username" placeholder="Username" />
            <input v-model="email" type="email" placeholder="Email" />
            <input v-model="password" type="password" placeholder="Password" />

            <select v-model="roleMode">
              <option value="custom">Custom Role Label</option>
              <option value="manager">Manager</option>
            </select>

            <input
              v-if="roleMode === 'custom'"
              v-model="customRole"
              placeholder="Role label, examples: Cashier, Cook, Server"
            />

            <button @click="addEmployee">Add Employee</button>
          </div>

          <p v-if="roleMode === 'manager'" class="manager-note">
            Manager access: this employee can add employees, view all lists,
            add inventory items, and edit all inventory fields.
          </p>
        </div>

        <div class="section">
          <h2>Employee List</h2>

          <table v-if="employees.length > 0">
            <thead>
              <tr>
                <th>Name</th>
                <th>Username</th>
                <th>Email</th>
                <th>Role Label</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="employee in employees" :key="employee.id">
                <td>{{ employee.name }}</td>
                <td>{{ employee.username }}</td>
                <td>{{ employee.email }}</td>
                <td>
                  <span
                    :class="
                      employee.role === 'manager'
                        ? 'badge managerBadge'
                        : 'badge normalBadge'
                    "
                  >
                    {{ formatRole(employee.role) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>

          <p v-else class="empty">No employees added yet.</p>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  data() {
    return {
      user: {},
      employees: [],

      name: '',
      username: '',
      email: '',
      password: '',

      roleMode: 'custom',
      customRole: ''
    }
  },

  computed: {
    canManage() {
      if (!this.user.role) return false
      return this.user.role === 'owner' || this.user.role === 'manager'
    }
  },

  async mounted() {
    const currentUser = JSON.parse(localStorage.getItem('currentUser'))

    if (!currentUser) {
      this.$router.push('/login')
      return
    }

    currentUser.role = currentUser.role.toLowerCase()
    this.user = currentUser

    await this.fetchEmployees()
  },

  methods: {
    formatRole(role) {
      if (!role) return ''

      return role
        .split(' ')
        .map(word => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ')
    },

    async fetchEmployees() {
      try {
        const response = await axios.get(
          `http://127.0.0.1:5000/api/employees/${this.user.restaurantId}`
        )

        this.employees = response.data.filter(employee => employee.role !== 'owner')
      } catch (error) {
        console.log(error)
      }
    },

    async addEmployee() {
      if (!this.name || !this.username || !this.email || !this.password) {
        alert('Fill all employee fields')
        return
      }

      let finalRole = ''

      if (this.roleMode === 'manager') {
        finalRole = 'manager'
      } else {
        if (!this.customRole.trim()) {
          alert('Enter a custom role label')
          return
        }

        finalRole = this.customRole.trim().toLowerCase()
      }

      try {
        await axios.post('http://127.0.0.1:5000/api/employees', {
          name: this.name,
          username: this.username,
          email: this.email,
          password: this.password,
          role: finalRole,
          restaurantId: this.user.restaurantId
        })

        this.name = ''
        this.username = ''
        this.email = ''
        this.password = ''
        this.roleMode = 'custom'
        this.customRole = ''

        await this.fetchEmployees()
      } catch (error) {
        alert(error.response?.data?.error || 'Could not add employee')
      }
    },

    logout() {
      localStorage.removeItem('currentUser')
      this.$router.push('/login')
    }
  }
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
  display: flex;
  background: #f3f4f6;
}

.sidebar {
  width: 240px;
  background: #111827;
  color: white;
  padding: 25px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sidebar h2 {
  color: #22c55e;
  margin-bottom: 25px;
}

.sidebar button {
  background: transparent;
  color: white;
  border: none;
  text-align: left;
  padding: 12px;
  border-radius: 10px;
  cursor: pointer;
}

.sidebar button:hover,
.active {
  background: #1f2937;
}

.logout {
  margin-top: auto;
  background: #dc2626 !important;
}

.main {
  flex: 1;
  padding: 35px;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.role {
  background: #dcfce7;
  color: #166534;
  padding: 10px 16px;
  border-radius: 999px;
  font-weight: bold;
}

.form-card,
.section {
  margin-top: 30px;
  background: white;
  padding: 25px;
  border-radius: 18px;
  box-shadow: 0 10px 25px rgba(0,0,0,0.08);
}

.form {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

input,
select {
  padding: 10px;
  border-radius: 8px;
  border: 1px solid #d1d5db;
}

button {
  padding: 10px 15px;
  background: #16a34a;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

.warning {
  margin-top: 30px;
  padding: 18px;
  background: #fee2e2;
  color: #991b1b;
  border-radius: 12px;
}

.manager-note {
  margin-top: 15px;
  padding: 14px;
  background: #eff6ff;
  color: #1e40af;
  border-left: 5px solid #2563eb;
  border-radius: 10px;
}

table {
  width: 100%;
  margin-top: 15px;
  border-collapse: collapse;
}

th,
td {
  padding: 14px;
  border-bottom: 1px solid #e5e7eb;
  text-align: left;
}

.badge {
  padding: 7px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: bold;
}

.managerBadge {
  background: #dbeafe;
  color: #1e40af;
}

.normalBadge {
  background: #dcfce7;
  color: #166534;
}

.empty {
  color: #6b7280;
}

@media (max-width: 900px) {
  .layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
  }
}
</style>