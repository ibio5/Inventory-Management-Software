<template>
  <div class="layout">
    <aside class="sidebar">
      <h2>Ingredientor</h2>

      <button @click="$router.push('/dashboard')">
        Dashboard
      </button>

      <button class="active">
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
          <h1>Inventory</h1>

          <p>
            {{
              canManage
                ? 'Manage all inventory lists'
                : 'Update inventory on hand'
            }}
          </p>
        </div>

        <span class="role">
          {{ formatRole(user.role) }}
        </span>
      </div>

      <!-- ADD ITEM -->
      <div
        class="form-card"
        v-if="canManage"
      >
        <h2>Add Inventory Item</h2>

        <div class="form">
          <input
            v-model="itemName"
            placeholder="Item name"
          />

          <input
            v-model="inventoryOnHand"
            type="number"
            placeholder="Inventory on hand"
          />

          <input
            v-model="inventoryMax"
            type="number"
            placeholder="Inventory max"
          />

          <select v-model="listType">
            <option value="">
              Select inventory list
            </option>

            <option
              v-for="label in roleLabels"
              :key="label"
              :value="label"
            >
              {{ formatRole(label) }}
            </option>
          </select>

          <button @click="addItem">
            Add Item
          </button>
        </div>
      </div>

      <!-- OWNER / MANAGER -->
      <div v-if="canManage">
        <div
          class="section"
          v-for="label in roleLabels"
          :key="label"
        >
          <h2>
            {{ formatRole(label) }}
            Inventory
          </h2>

          <table
            v-if="itemsForRole(label).length > 0"
          >
            <thead>
              <tr>
                <th>Item</th>
                <th>Inventory On Hand</th>
                <th>Inventory Max</th>
                <th>Status</th>
                <th>Delete</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="item in itemsForRole(label)"
                :key="item.id"
              >
                <td>
                  <input
                    v-model="item.name"
                    @change="updateItem(item)"
                  />
                </td>

                <td>
                  <input
                    type="number"
                    v-model.number="item.inventoryOnHand"
                    @change="updateItem(item)"
                    :class="{
                      lowInput:
                        isLowStock(item)
                    }"
                  />
                </td>

                <td>
                  <input
                    type="number"
                    v-model.number="item.inventoryMax"
                    @change="updateItem(item)"
                  />
                </td>

                <td>
                  <span
                    :class="
                      isLowStock(item)
                        ? 'badge lowBadge'
                        : 'badge goodBadge'
                    "
                  >
                    {{
                      isLowStock(item)
                        ? 'Low Stock'
                        : 'Good'
                    }}
                  </span>
                </td>

                <td>
                  <button
                    class="delete"
                    @click="deleteItem(item.id)"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            </tbody>
          </table>

          <p
            v-else
            class="empty"
          >
            No items yet.
          </p>
        </div>
      </div>

      <!-- NORMAL EMPLOYEE -->
      <div
        v-else
        class="section"
      >
        <h2>
          {{ formatRole(user.role) }}
          Inventory
        </h2>

        <table
          v-if="visibleItems.length > 0"
        >
          <thead>
            <tr>
              <th>Item</th>
              <th>Inventory On Hand</th>
              <th>Inventory Max</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="item in visibleItems"
              :key="item.id"
            >
              <td>
                {{ item.name }}
              </td>

              <td>
                <input
                  type="number"
                  v-model.number="
                    item.inventoryOnHand
                  "
                  @change="updateItem(item)"
                  :class="{
                    lowInput:
                      isLowStock(item)
                  }"
                />
              </td>

              <td>
                {{ item.inventoryMax }}
              </td>

              <td>
                <span
                  :class="
                    isLowStock(item)
                      ? 'badge lowBadge'
                      : 'badge goodBadge'
                  "
                >
                  {{
                    isLowStock(item)
                      ? 'Low Stock'
                      : 'Good'
                  }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>

        <p
          v-else
          class="empty"
        >
          No inventory items yet.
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
      employees: [],
      items: [],

      itemName: '',
      inventoryOnHand: '',
      inventoryMax: '',
      listType: ''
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

    roleLabels() {
      const labels = this.employees
        .map(employee => employee.role)
        .filter(role => role !== 'owner')

      return [...new Set(labels)]
    },

    visibleItems() {
      return this.items.filter(
        item => item.listType === this.user.role
      )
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

    await this.fetchEmployees()
    await this.fetchInventory()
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

    itemsForRole(role) {
      return this.items.filter(
        item => item.listType === role
      )
    },

    isLowStock(item) {
      return (
        Number(item.inventoryOnHand) <=
        Number(item.inventoryMax) * 0.25
      )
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

      if (
        this.roleLabels.length > 0 &&
        !this.listType
      ) {
        this.listType =
          this.roleLabels[0]
      }
    },

    async fetchInventory() {
      const response = await axios.get(
        `http://127.0.0.1:5000/api/inventory/${this.user.restaurantId}`
      )

      this.items = response.data
    },

    async addItem() {
      if (
        !this.itemName ||
        this.inventoryOnHand === '' ||
        this.inventoryMax === '' ||
        !this.listType
      ) {
        alert(
          'Fill all fields'
        )
        return
      }

      await axios.post(
        'http://127.0.0.1:5000/api/inventory',
        {
          name: this.itemName,
          inventoryOnHand: Number(
            this.inventoryOnHand
          ),
          inventoryMax: Number(
            this.inventoryMax
          ),
          listType: this.listType,
          restaurantId:
            this.user.restaurantId
        }
      )

      this.itemName = ''
      this.inventoryOnHand = ''
      this.inventoryMax = ''

      await this.fetchInventory()
    },

    async updateItem(item) {
      await axios.put(
        `http://127.0.0.1:5000/api/inventory/${item.id}`,
        {
          name: item.name,
          inventoryOnHand: Number(
            item.inventoryOnHand
          ),
          inventoryMax: Number(
            item.inventoryMax
          )
        }
      )

      await this.fetchInventory()
    },

    async deleteItem(id) {
      await axios.delete(
        `http://127.0.0.1:5000/api/inventory/${id}`
      )

      await this.fetchInventory()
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

td input {
  width: 100%;
}

.delete {
  background: #dc2626;
}

.empty {
  color: #6b7280;
}

.lowInput {
  border: 2px solid #dc2626;
  background: #fee2e2;
  color: #991b1b;
  font-weight: bold;
}

.badge {
  padding: 7px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: bold;
}

.lowBadge {
  background: #fee2e2;
  color: #991b1b;
}

.goodBadge {
  background: #dcfce7;
  color: #166534;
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