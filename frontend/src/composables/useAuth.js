import { computed, ref } from "vue";
import * as authApi from "../api/auth.js";
import { request } from "../api/client.js";

// Non-secret marker so guests do not call the refresh endpoint on every page load.
const SESSION_HINT = "comments-session";
localStorage.removeItem("comments-auth");

// The access token is kept in memory only.
const session = ref(null);
let refreshing = null;

function save(data) {
  if (!data) {
    session.value = null;
    localStorage.removeItem(SESSION_HINT);
    return;
  }
  const { user, access } = data;
  session.value = {
    user: { id: user.id, userName: user.user_name, email: user.email, homePage: user.home_page },
    access,
  };
  localStorage.setItem(SESSION_HINT, "1");
}

// Refresh tokens are single-use, so tabs must not refresh at the same time.
function withLock(task) {
  return navigator.locks ? navigator.locks.request("comments-auth", task) : task();
}

function refreshSession() {
  refreshing ??= withLock(async () => {
    try {
      save(await authApi.refresh());
      return true;
    } catch (error) {
      if (error.status === 401) save(null);
      return false;
    }
  }).finally(() => {
    refreshing = null;
  });
  return refreshing;
}

function restoreSession() {
  if (localStorage.getItem(SESSION_HINT)) return refreshSession();
}

async function authRequest(path, options = {}) {
  try {
    return await request(path, { ...options, token: session.value?.access });
  } catch (error) {
    if (error.status !== 401 || !session.value) throw error;
    if (!(await refreshSession())) throw error;
    return request(path, { ...options, token: session.value?.access });
  }
}

async function register(form) {
  save(await authApi.register(form));
}

async function logout() {
  try {
    await withLock(() => authApi.logout());
  } catch {
    window.alert("Не удалось выйти. Проверьте соединение и попробуйте ещё раз.");
    return;
  }
  save(null);
}

const user = computed(() => session.value?.user ?? null);

export function useAuth() {
  return { user, register, logout, restoreSession, authRequest };
}
