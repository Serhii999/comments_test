import { request } from "./client.js";

export function register({ userName, email, homePage, password }) {
  return request("/auth/register/", {
    method: "POST",
    body: { user_name: userName, email, home_page: homePage, password },
  });
}

// The refresh token travels in an HttpOnly cookie that the browser attaches automatically.
export function refresh() {
  return request("/auth/refresh/", { method: "POST", body: {} });
}

export function logout() {
  return request("/auth/logout/", { method: "POST", body: {} });
}
