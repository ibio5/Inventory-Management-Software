<template>
  <div class="auth-page">
    <div class="auth-card">
      <h1>Ingredientor</h1>
      <p class="subtitle">Register your restaurant</p>

      <h2>Owner Registration</h2>

      <form @submit.prevent="registerRestaurant">
        <label>Restaurant Name</label>
        <input v-model="restaurantName" type="text" />

        <label>Owner Full Name</label>
        <input v-model="name" type="text" />

        <label>Username</label>
        <input v-model="username" type="text" />

        <label>Email</label>
        <input v-model="email" type="email" />

        <label>Password</label>
        <input v-model="password" type="password" />

        <button type="submit">Create Restaurant</button>
      </form>

      <p class="switch-text">
        Already have an account?
        <RouterLink to="/login">Login</RouterLink>
      </p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  data() {
    return {
      restaurantName: '',
      name: '',
      username: '',
      email: '',
      password: ''
    }
  },
  methods: {
    async registerRestaurant() {
      try {
        const response = await axios.post(
          'http://127.0.0.1:5000/api/register-restaurant',
          {
            restaurantName: this.restaurantName,
            name: this.name,
            username: this.username,
            email: this.email,
            password: this.password
          }
        )

        alert(response.data.message)

        this.$router.push('/login')
      } catch (error) {
        alert(error.response.data.error)
      }
    }
  }
}
</script>