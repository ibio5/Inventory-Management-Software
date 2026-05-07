<template>
  <div class="auth-page">
    <div class="auth-card">
      <h1>Ingredientor</h1>
      <p class="subtitle">Restaurant inventory made simple</p>

      <h2>Login</h2>

      <form @submit.prevent="login">
        <label>Email</label>
        <input type="email" v-model="email" />

        <label>Password</label>
        <input type="password" v-model="password" />

        <button type="submit">Login</button>
      </form>

      <p class="switch-text">
        Don’t have an account?
        <RouterLink to="/register">Create one</RouterLink>
      </p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  data() {
    return {
      email: '',
      password: ''
    }
  },
  methods: {
    async login() {
      try {
        const response = await axios.post(
          'http://127.0.0.1:5000/api/login',
          {
            email: this.email,
            password: this.password
          }
        )

        localStorage.setItem(
          'currentUser',
          JSON.stringify(response.data.user)
        )

        alert(response.data.message)

        this.$router.push('/dashboard')
      } catch (error) {
        alert(error.response.data.error)
      }
    }
  }
}
</script>