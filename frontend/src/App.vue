<script setup>
import { computed, ref } from "vue";
import CommentCard from "./components/CommentCard.vue";
import CommentFormModal from "./components/CommentFormModal.vue";
import { mockComments } from "./data/mockComments.js";

const PAGE_SIZE = 25;
const comments = ref([...mockComments]);
const formOpen = ref(false);
const sortField = ref("createdAt");
const sortDirection = ref("desc");
const page = ref(1);

const sortedComments = computed(() => {
  const direction = sortDirection.value === "asc" ? 1 : -1;
  return [...comments.value].sort((left, right) => {
    const leftValue = left[sortField.value];
    const rightValue = right[sortField.value];
    if (sortField.value === "createdAt") {
      return (new Date(leftValue) - new Date(rightValue)) * direction;
    }
    return String(leftValue).localeCompare(String(rightValue), "en") * direction;
  });
});

const pageCount = computed(() => Math.max(1, Math.ceil(sortedComments.value.length / PAGE_SIZE)));

const pageComments = computed(() => {
  const start = (page.value - 1) * PAGE_SIZE;
  return sortedComments.value.slice(start, start + PAGE_SIZE);
});

function toggleSort(field) {
  if (sortField.value === field) {
    sortDirection.value = sortDirection.value === "asc" ? "desc" : "asc";
  } else {
    sortField.value = field;
    sortDirection.value = field === "createdAt" ? "desc" : "asc";
  }
  page.value = 1;
}

function sortMark(field) {
  if (sortField.value !== field) return "";
  return sortDirection.value === "asc" ? " ↑" : " ↓";
}

function goToPage(nextPage) {
  page.value = Math.min(pageCount.value, Math.max(1, nextPage));
}

function addComment(payload) {
  comments.value = [
    {
      id: Date.now(),
      createdAt: new Date().toISOString(),
      replies: [],
      ...payload,
    },
    ...comments.value,
  ];
  formOpen.value = false;
  sortField.value = "createdAt";
  sortDirection.value = "desc";
  page.value = 1;
}

function formatDate(value) {
  const date = new Date(value);
  const day = String(date.getUTCDate()).padStart(2, "0");
  const month = String(date.getUTCMonth() + 1).padStart(2, "0");
  const year = String(date.getUTCFullYear()).slice(-2);
  const hours = String(date.getUTCHours()).padStart(2, "0");
  const minutes = String(date.getUTCMinutes()).padStart(2, "0");
  return `${day}.${month}.${year} в ${hours}:${minutes}`;
}
</script>

<template>
  <main class="page">
    <header class="page-head">
      <div>
        <h1>Комментарии</h1>
        <p>Корневые записи показаны таблицей. Ответы идут каскадом под своей записью.</p>
      </div>
      <button class="add-button" type="button" @click="formOpen = true">Добавить комментарий</button>
    </header>

    <CommentFormModal :open="formOpen" @close="formOpen = false" @submit="addComment" />

    <section class="board">
      <table>
        <thead>
          <tr>
            <th>
              <button type="button" @click="toggleSort('userName')">
                User Name{{ sortMark("userName") }}
              </button>
            </th>
            <th>
              <button type="button" @click="toggleSort('email')">
                E-mail{{ sortMark("email") }}
              </button>
            </th>
            <th>
              <button type="button" @click="toggleSort('createdAt')">
                Дата{{ sortMark("createdAt") }}
              </button>
            </th>
          </tr>
        </thead>
        <tbody v-for="comment in pageComments" :key="comment.id">
          <tr class="root-row">
            <td>
              <strong>{{ comment.userName }}</strong>
            </td>
            <td>{{ comment.email }}</td>
            <td>
              <div class="root-date">
                <span>{{ formatDate(comment.createdAt) }}</span>
                <button class="reply" type="button">Ответить</button>
              </div>
            </td>
          </tr>
          <tr class="thread-row">
            <td colspan="3">
              <CommentCard :comment="comment" hide-header />
            </td>
          </tr>
        </tbody>
      </table>
    </section>

    <nav class="pager" aria-label="Страницы комментариев">
      <button type="button" :disabled="page === 1" @click="goToPage(page - 1)">Назад</button>
      <span>Страница {{ page }} из {{ pageCount }}</span>
      <button type="button" :disabled="page === pageCount" @click="goToPage(page + 1)">Вперёд</button>
    </nav>
  </main>
</template>

<style>
:root {
  color: #1d2433;
  background: #f3f5f9;
  font-family: "Segoe UI", system-ui, sans-serif;
}

body {
  margin: 0;
}

.page {
  width: min(980px, calc(100% - 32px));
  margin: 32px auto 48px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: end;
  margin-bottom: 16px;
}

h1 {
  margin: 0 0 6px;
  font-size: 28px;
}

.page-head p,
.hint {
  margin: 0;
  color: #6b7386;
}

.add-button {
  border: 0;
  border-radius: 8px;
  padding: 10px 14px;
  background: #3d6fd8;
  color: #fff;
  cursor: pointer;
  font: inherit;
  white-space: nowrap;
}

.board {
  overflow-x: auto;
  border: 1px solid #e3e8f1;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 10px 30px rgba(36, 48, 74, 0.06);
}

table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
}

th,
td {
  padding: 12px 16px;
  text-align: left;
  vertical-align: top;
}

thead {
  background: #f7f9fc;
}

th button {
  border: 0;
  padding: 0;
  background: transparent;
  color: #31415f;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.root-row td {
  border-top: 1px solid #edf1f7;
  color: #4d5870;
  font-size: 14px;
}

.root-date {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}

.reply {
  border: 0;
  background: transparent;
  color: #3d6fd8;
  cursor: pointer;
  font: inherit;
}

.thread-row td {
  padding-top: 0;
  padding-bottom: 8px;
}

.pager {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 18px;
}

.pager button {
  border: 1px solid #d5dcea;
  border-radius: 8px;
  padding: 8px 12px;
  background: #fff;
  cursor: pointer;
}

.pager button:disabled {
  opacity: 0.45;
  cursor: default;
}

@media (max-width: 720px) {
  .page {
    width: min(980px, calc(100% - 20px));
    margin-top: 20px;
  }

  .page-head {
    flex-direction: column;
    align-items: start;
  }

  th,
  td {
    padding: 10px 12px;
  }

  th:nth-child(2),
  .root-row td:nth-child(2) {
    display: none;
  }

  .root-date {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
