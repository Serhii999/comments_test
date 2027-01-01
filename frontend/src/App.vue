<script setup>
import { computed, ref } from "vue";
import CommentCard from "./components/CommentCard.vue";
import CommentFormModal from "./components/CommentFormModal.vue";
import RegisterModal from "./components/RegisterModal.vue";
import { useAuth } from "./composables/useAuth.js";
import { mockComments } from "./data/mockComments.js";

const PAGE_SIZE = 25;
const SORT_OPTIONS = [
  { field: "userName", label: "User Name" },
  { field: "email", label: "E-mail" },
  { field: "createdAt", label: "Дата" },
];

const comments = ref([...mockComments]);
const formOpen = ref(false);
const registerOpen = ref(false);
const { user, logout, restoreSession } = useAuth();
restoreSession();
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

function sortLabel({ field, label }) {
  if (sortField.value !== field) return `Сортировать: ${label}`;
  const direction = sortDirection.value === "asc" ? "по возрастанию" : "по убыванию";
  return `${label}: ${direction}`;
}

function goToPage(nextPage) {
  page.value = Math.min(pageCount.value, Math.max(1, nextPage));
  window.scrollTo({ top: 0, behavior: "smooth" });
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
</script>

<template>
  <main class="page">
    <header class="page-head">
      <h1>
        Комментарии
        <span class="count">{{ comments.length }}</span>
      </h1>
      <div class="head-actions">
        <template v-if="user">
          <span class="current-user" :title="user.email">{{ user.userName }}</span>
          <button class="secondary-button logout-button" type="button" @click="logout">Выйти</button>
        </template>
        <button v-else class="secondary-button register-button" type="button" @click="registerOpen = true">
          Регистрация
        </button>
        <button class="add-button" type="button" @click="formOpen = true">Добавить комментарий</button>
      </div>
    </header>

    <CommentFormModal :open="formOpen" @close="formOpen = false" @submit="addComment" />
    <RegisterModal v-if="registerOpen" @close="registerOpen = false" />

    <div class="sort-bar" role="group" aria-label="Сортировка комментариев">
      <span class="sort-title">Сортировка:</span>
      <button
        v-for="option in SORT_OPTIONS"
        :key="option.field"
        class="sort-button"
        :class="{ active: sortField === option.field }"
        type="button"
        :aria-pressed="sortField === option.field"
        :aria-label="sortLabel(option)"
        @click="toggleSort(option.field)"
      >
        {{ option.label }}
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <path
            v-if="sortField !== option.field"
            d="m5 6 3-3 3 3M5 10l3 3 3-3"
          />
          <path v-else-if="sortDirection === 'asc'" d="M8 13V3M4 7l4-4 4 4" />
          <path v-else d="M8 3v10M4 9l4 4 4-4" />
        </svg>
      </button>
    </div>

    <section class="board">
      <CommentCard v-for="comment in pageComments" :key="comment.id" :comment="comment" />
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
  color: #1f2140;
  background: #f7f8fb;
  font-family: "Open Sans", "Segoe UI", system-ui, sans-serif;
}

body {
  margin: 0;
}

.page {
  width: min(820px, calc(100% - 32px));
  margin: 40px auto 56px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

h1 {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin: 0;
  font-size: 26px;
}

.count {
  color: #8a8fa3;
  font-size: 18px;
  font-weight: 400;
}

.head-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  min-width: 0;
}

.current-user {
  color: #33364d;
  font-size: 14px;
  font-weight: 600;
  overflow-wrap: anywhere;
}

.secondary-button {
  border: 1px solid #c9c9f0;
  border-radius: 4px;
  padding: 10px 16px;
  background: #fff;
  color: #4a4ac4;
  cursor: pointer;
  font: inherit;
  font-size: 14px;
  font-weight: 600;
  transition: background 0.15s;
}

.secondary-button:hover {
  background: #ececf9;
}

.add-button {
  border: 1px solid transparent;
  border-radius: 4px;
  padding: 10px 16px;
  background: #5b5bd6;
  color: #fff;
  cursor: pointer;
  font: inherit;
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  transition: background 0.15s;
}

.add-button:hover {
  background: #4a4ac4;
}

.sort-bar,
.board {
  background: #fff;
  box-shadow: 0 6px 24px rgba(40, 44, 80, 0.08);
}

.sort-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-bottom: 12px;
  padding: 10px 28px;
  font-size: 13px;
}

.sort-title {
  margin-right: 6px;
  color: #6f7488;
}

.sort-button {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 0;
  border-radius: 4px;
  padding: 6px 10px;
  background: transparent;
  color: #4d5170;
  cursor: pointer;
  font: inherit;
  font-weight: 600;
  transition: background 0.15s, color 0.15s;
}

.sort-button:hover {
  background: #f1f3f7;
}

.sort-button.active {
  background: #ececf9;
  color: #4a4ac4;
}

.sort-button svg {
  fill: none;
  stroke: currentColor;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.sort-button:not(.active) svg {
  opacity: 0.5;
}

.board {
  padding: 28px;
}

.pager {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 24px;
  color: #4d5170;
  font-size: 14px;
}

.pager button {
  border: 1px solid #dcdfea;
  border-radius: 4px;
  padding: 8px 14px;
  background: #fff;
  color: inherit;
  cursor: pointer;
  font: inherit;
}

.pager button:hover:not(:disabled) {
  border-color: #5b5bd6;
  color: #5b5bd6;
}

.pager button:disabled {
  opacity: 0.45;
  cursor: default;
}

@media (max-width: 640px) {
  .page {
    width: calc(100% - 20px);
    margin-top: 20px;
  }

  .page-head {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .head-actions > .register-button,
  .head-actions > .add-button,
  .current-user {
    flex: 1 1 auto;
  }

  .head-actions > .add-button {
    flex-basis: 100%;
  }

  .sort-bar {
    padding: 8px 10px;
    gap: 4px;
  }

  .sort-title {
    width: 100%;
    padding-left: 8px;
  }

  .sort-button {
    padding: 6px 8px;
  }

  .board {
    padding: 14px 12px;
  }
}
</style>
