<template>
  <div class="layout">
    <aside class="sidebar">
      <h2>Ingredientor</h2>

      <button class="active">
        Dashboard
      </button>

      <button @click="$router.push('/inventory')">
        Inventory
      </button>

      <button
        v-if="canManage"
        @click="$router.push('/employees')"
      >
        Employees
      </button>

      <button class="logout" @click="logout">
        Logout
      </button>
    </aside>

    <main class="main">
      <div class="topbar">
        <div>
          <h1>{{ user.restaurantName }}</h1>
          <p>Restaurant Dashboard</p>
        </div>

        <span class="role">
          {{ formatRole(user.role) }}
        </span>
      </div>

      <div class="welcome-card">
        <h2>Welcome back, {{ user.name }}</h2>

        <p>
          Manage restaurant inventory, employees,
          and low stock alerts.
        </p>
      </div>

      <!-- STATS -->
      <div class="cards">
        <div class="card">
          <h3>Your Role</h3>
          <p class="small">
            {{ formatRole(user.role) }}
          </p>
        </div>

        <div class="card">
          <h3>Total Inventory Items</h3>
          <p>{{ items.length }}</p>
        </div>

        <div
          class="card danger"
          v-if="canManage"
        >
          <h3>Low Stock Items</h3>
          <p>{{ lowStockItems.length }}</p>
        </div>

        <div
          class="card"
          v-if="canManage"
        >
          <h3>Total Employees</h3>
          <p>{{ employees.length }}</p>
        </div>
      </div>

      <!-- MANAGER / OWNER ONLY -->
      <div v-if="canManage">
        <div class="grid">
          <!-- LOW STOCK -->
          <div class="panel">
            <h2>Low Stock Alerts</h2>

            <div
              v-if="lowStockItems.length > 0"
            >
              <div
                class="alert-row"
                v-for="item in lowStockItems"
                :key="item.id"
              >
                <div>
                  <strong>{{ item.name }}</strong>

                  <p>
                    {{ formatRole(item.listType) }}
                    list
                  </p>
                </div>

                <span class="low">
                  {{ item.inventoryOnHand }} /
                  {{ item.inventoryMax }}
                </span>
              </div>
            </div>

            <p
              v-else
              class="empty"
            >
              No low stock items.
            </p>
          </div>

          <!-- EMPLOYEES -->
          <div class="panel">
            <h2>Employees</h2>

            <div
              v-if="employees.length > 0"
            >
              <div
                class="employee-row"
                v-for="employee in employees"
                :key="employee.id"
              >
                <div>
                  <strong>
                    {{ employee.name }}
                  </strong>

                  <p>
                    {{
                      formatRole(employee.role)
                    }}
                  </p>
                </div>
              </div>
            </div>

            <p
              v-else
              class="empty"
            >
              No employees yet.
            </p>

            <button
              class="action-btn"
              @click="$router.push('/employees')"
            >
              Manage Employees
            </button>
          </div>
        </div>

        <!-- INVENTORY LISTS -->
        <div class="panel">
          <h2>Inventory Lists</h2>

          <div class="list-grid">
            <div
              class="list-card"
              v-for="label in roleLabels"
              :key="label"
            >
              <h3>
                {{ formatRole(label) }}
              </h3>

              <p>
                {{
                  items.filter(
                    item =>
                      item.listType === label
                  ).length
                }}
                items
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- NORMAL EMPLOYEE -->
      <div
        v-else
        class="panel"
      >
        <h2>Your Access</h2>

        <p>
          You can edit only your inventory on hand values.
        </p>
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
      items: [],
      employees: []
    }
  },

  computed: {
    canManage() {
      if (!this.user.role) return false

      return (
        this.user.role === 'owner' ||
        this.user.role === 'manager'
      )
    },

    lowStockItems() {
      return this.items.filter(
        item =>
          Number(item.inventoryOnHand) <=
          Number(item.inventoryMax) * 0.25
      )
    },

    roleLabels() {
      const labels = this.employees
        .map(employee => employee.role)
        .filter(
          role => role !== 'owner'
        )

      return [...new Set(labels)]
    }
  },

  async mounted() {
    const currentUser = JSON.parse(
      localStorage.getItem('currentUser')
    )

    if (!currentUser) {
      this.$router.push('/login')
      return
    }

    currentUser.role =
      currentUser.role.toLowerCase()

    this.user = currentUser

    await this.fetchInventory()
    await this.fetchEmployees()
  },

  methods: {
    formatRole(role) {
      if (!role) return ''

      return role
        .split(' ')
        .map(
          word =>
            word.charAt(0).toUpperCase() +
            word.slice(1)
        )
        .join(' ')
    },

    async fetchInventory() {
      const response = await axios.get(
        `http://127.0.0.1:5000/api/inventory/${this.user.restaurantId}`
      )

      this.items = response.data
    },

    async fetchEmployees() {
      const response = await axios.get(
        `http://127.0.0.1:5000/api/employees/${this.user.restaurantId}`
      )

      this.employees =
        response.data.filter(
          employee =>
            employee.role !== 'owner'
        )
    },

    logout() {
      localStorage.removeItem(
        'currentUser'
      )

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

.welcome-card {
  margin-top: 25px;
  background: linear-gradient(
    135deg,
    #16a34a,
    #111827
  );

  color: white;
  padding: 30px;
  border-radius: 20px;
}

.cards {
  display: flex;
  gap: 20px;
  margin-top: 30px;
  flex-wrap: wrap;
}

.card {
  background: white;
  padding: 25px;
  border-radius: 18px;
  width: 220px;
  box-shadow: 0 10px 25px
    rgba(0,0,0,0.08);
}

.card p {
  font-size: 34px;
  font-weight: bold;
}

.small {
  font-size: 24px !important;
}

.danger {
  border-left: 6px solid #dc2626;
}

.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 25px;
  margin-top: 30px;
}

.panel {
  background: white;
  padding: 25px;
  border-radius: 18px;
  box-shadow: 0 10px 25px
    rgba(0,0,0,0.08);

  margin-top: 30px;
}

.grid .panel {
  margin-top: 0;
}

.alert-row,
.employee-row {
  padding: 14px 0;
  border-bottom: 1px solid #e5e7eb;
}

.alert-row {
  display: flex;
  justify-content: space-between;
}

.low {
  color: #dc2626;
  font-weight: bold;
}

.empty {
  color: #6b7280;
}

.action-btn {
  margin-top: 20px;
  padding: 12px;
  width: 100%;
  border: none;
  border-radius: 10px;
  background: #16a34a;
  color: white;
  cursor: pointer;
}

.list-grid {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.list-card {
  background: #f9fafb;
  padding: 20px;
  border-radius: 14px;
  min-width: 180px;
}

@media (max-width: 900px) {
  .layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
  }

  .grid {
    grid-template-columns: 1fr;
  }
}
</style>