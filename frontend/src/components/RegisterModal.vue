<script setup>
import { onBeforeUnmount, onMounted, reactive, ref } from "vue";
import { useAuth } from "../composables/useAuth.js";

const emit = defineEmits(["close"]);
const { register } = useAuth();

const SERVER_FIELDS = { user_name: "userName", email: "email", home_page: "homePage", password: "password" };
const SERVER_MESSAGES = [
  [/user name is already taken/i, "Это имя уже занято."],
  [/e-mail is already registered/i, "Этот e-mail уже зарегистрирован."],
  [/already taken/i, "Имя или e-mail уже заняты."],
  [/too common/i, "Пароль слишком простой."],
  [/entirely numeric/i, "Пароль не может состоять только из цифр."],
  [/too similar/i, "Пароль слишком похож на имя или e-mail."],
  [/too short/i, "Пароль должен быть не короче 8 символов."],
  [/valid email/i, "Укажите корректный e-mail."],
  [/valid URL/i, "Укажите URL вида https://example.com."],
];

const form = reactive({ userName: "", email: "", homePage: "", password: "", passwordConfirm: "" });
const errors = ref({});
const formError = ref("");
const submitting = ref(false);
const firstInput = ref(null);

function translate(message) {
  return SERVER_MESSAGES.find(([pattern]) => pattern.test(message))?.[1] ?? message;
}

function validate() {
  const next = {};
  if (!/^[A-Za-z0-9]+$/.test(form.userName)) next.userName = "Только латинские буквы и цифры.";
  else if (form.userName.length > 50) next.userName = "Не больше 50 символов.";
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) next.email = "Укажите корректный e-mail.";
  if (form.homePage && !/^https?:\/\/\S+$/i.test(form.homePage)) {
    next.homePage = "Укажите URL вида https://example.com.";
  }
  if (form.password.length < 8) next.password = "Пароль должен быть не короче 8 символов.";
  if (form.passwordConfirm !== form.password) next.passwordConfirm = "Пароли не совпадают.";
  errors.value = next;
  return Object.keys(next).length === 0;
}

function showServerErrors(error) {
  if (error.status !== 400 || !error.data) {
    formError.value = "Не удалось связаться с сервером. Попробуйте ещё раз.";
    return;
  }
  const next = {};
  const general = [];
  for (const [key, value] of Object.entries(error.data)) {
    const message = [value].flat().map(translate).join(" ");
    if (SERVER_FIELDS[key]) next[SERVER_FIELDS[key]] = message;
    else general.push(message);
  }
  errors.value = next;
  formError.value = general.join(" ");
}

async function submit() {
  if (submitting.value) return;
  formError.value = "";
  if (!validate()) return;
  submitting.value = true;
  try {
    await register(form);
    emit("close");
  } catch (error) {
    showServerErrors(error);
  } finally {
    submitting.value = false;
  }
}

function close() {
  if (!submitting.value) emit("close");
}

function onKeydown(event) {
  if (event.key === "Escape") close();
}

onMounted(() => {
  document.body.style.overflow = "hidden";
  window.addEventListener("keydown", onKeydown);
  firstInput.value?.focus();
});

onBeforeUnmount(() => {
  document.body.style.overflow = "";
  window.removeEventListener("keydown", onKeydown);
});
</script>

<template>
  <div class="overlay" @click.self="close">
    <section class="modal register-modal" role="dialog" aria-modal="true" aria-labelledby="register-title">
      <header class="modal-head">
        <h2 id="register-title">Регистрация</h2>
        <button class="icon-button" type="button" aria-label="Закрыть" @click="close">×</button>
      </header>

      <form class="form" novalidate @submit.prevent="submit">
        <label>
          User Name
          <input ref="firstInput" v-model.trim="form.userName" name="userName" autocomplete="username" />
          <span v-if="errors.userName" class="error">{{ errors.userName }}</span>
        </label>

        <label>
          E-mail
          <input v-model.trim="form.email" name="email" type="email" autocomplete="email" />
          <span v-if="errors.email" class="error">{{ errors.email }}</span>
        </label>

        <label>
          <span>Home page <small>(необязательно)</small></span>
          <input v-model.trim="form.homePage" name="homePage" placeholder="https://example.com" autocomplete="url" />
          <span v-if="errors.homePage" class="error">{{ errors.homePage }}</span>
        </label>

        <label>
          Пароль
          <input v-model="form.password" name="password" type="password" autocomplete="new-password" />
          <span v-if="errors.password" class="error">{{ errors.password }}</span>
        </label>

        <label>
          Повторите пароль
          <input v-model="form.passwordConfirm" name="passwordConfirm" type="password" autocomplete="new-password" />
          <span v-if="errors.passwordConfirm" class="error">{{ errors.passwordConfirm }}</span>
        </label>

        <p v-if="formError" class="error form-error" role="alert">{{ formError }}</p>

        <div class="actions">
          <button class="ghost" type="button" :disabled="submitting" @click="close">Отмена</button>
          <button class="primary" type="submit" :disabled="submitting">
            {{ submitting ? "Регистрация…" : "Зарегистрироваться" }}
          </button>
        </div>
      </form>
    </section>
  </div>
</template>

<style scoped>
.overlay {
  position: fixed;
  inset: 0;
  z-index: 20;
  display: grid;
  place-items: center;
  padding: 20px;
  background: rgba(24, 32, 48, 0.45);
}

.modal {
  width: min(420px, 100%);
  max-height: calc(100vh - 40px);
  overflow: auto;
  border-radius: 6px;
  background: #fff;
  box-shadow: 0 18px 50px rgba(24, 32, 48, 0.2);
}

.modal-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 20px 0;
}

h2 {
  margin: 0;
  font-size: 22px;
}

.form {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px 20px 20px;
}

label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  color: #31415f;
  font-size: 14px;
  font-weight: 600;
}

small {
  color: #6f7488;
  font-weight: 400;
}

input {
  border: 1px solid #d5dcea;
  border-radius: 4px;
  padding: 8px 10px;
  font: inherit;
  font-weight: 400;
}

.error {
  color: #b42318;
  font-size: 13px;
  font-weight: 400;
}

.form-error {
  margin: 0;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 4px;
}

button {
  border-radius: 4px;
  cursor: pointer;
  font: inherit;
}

button:disabled {
  opacity: 0.6;
  cursor: default;
}

.ghost {
  border: 1px solid #d5dcea;
  padding: 8px 12px;
  background: #fff;
}

.primary {
  border: 0;
  padding: 8px 14px;
  background: #5b5bd6;
  color: #fff;
}

.icon-button {
  border: 0;
  background: transparent;
  font-size: 24px;
  line-height: 1;
}
</style>
