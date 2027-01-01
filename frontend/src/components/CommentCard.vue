<script setup>
import { computed, ref } from "vue";

const props = defineProps({
  comment: {
    type: Object,
    required: true,
  },
  depth: {
    type: Number,
    default: 0,
  },
});

const MAX_INDENT_DEPTH = 6;
const AVATAR_COLORS = ["#dcdcf7", "#f3dfd2", "#d6e8f5", "#dcefe2", "#f4dbe6", "#efe8cf"];

const repliesOpen = ref(true);

function countReplies(comment) {
  return (comment.replies || []).reduce(
    (total, reply) => total + 1 + countReplies(reply),
    0,
  );
}

const replyCount = computed(() => countReplies(props.comment));

const avatarColor = computed(() => {
  let hash = 0;
  for (const char of props.comment.userName.toLowerCase()) {
    hash = (hash * 31 + char.charCodeAt(0)) % 997;
  }
  return AVATAR_COLORS[hash % AVATAR_COLORS.length];
});

function replyWord(count) {
  const mod10 = count % 10;
  const mod100 = count % 100;
  if (mod10 === 1 && mod100 !== 11) return "ответ";
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return "ответа";
  return "ответов";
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

function initials(name) {
  return name.slice(0, 2).toUpperCase();
}
</script>

<template>
  <article
    class="comment"
    :class="{ root: depth === 0, nested: depth > 0, indented: depth > 0 && depth <= MAX_INDENT_DEPTH }"
  >
    <header class="comment-head">
      <div class="avatar" :style="{ background: avatarColor }" aria-hidden="true">
        {{ initials(comment.userName) }}
      </div>
      <div class="meta">
        <div class="meta-top">
          <a
            v-if="comment.homePage"
            class="name"
            :href="comment.homePage"
            :title="comment.homePage"
            target="_blank"
            rel="noreferrer"
          >{{ comment.userName }}</a>
          <span v-else class="name">{{ comment.userName }}</span>
          <time :datetime="comment.createdAt">{{ formatDate(comment.createdAt) }}</time>
        </div>
        <span class="email">{{ comment.email }}</span>
      </div>
      <button class="reply" type="button">
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <path d="M6.5 3.5 2.5 7.5l4 4M3 7.5h6.5a4 4 0 0 1 4 4v1" />
        </svg>
        <span>Ответить</span>
      </button>
    </header>

    <blockquote v-if="comment.quote" class="quote">{{ comment.quote }}</blockquote>
    <p class="text" v-html="comment.text"></p>

    <div v-if="comment.attachment" class="attachment">
      <span v-if="comment.attachment.type === 'image'" class="thumb">IMG</span>
      <span v-else class="file">TXT</span>
      <span>{{ comment.attachment.name }}</span>
    </div>

    <button
      v-if="replyCount"
      class="toggle-replies"
      type="button"
      :aria-expanded="repliesOpen"
      @click="repliesOpen = !repliesOpen"
    >
      <svg :class="{ closed: !repliesOpen }" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true">
        <path d="m4 6 4 4 4-4" />
      </svg>
      {{ repliesOpen ? "Свернуть" : "Показать" }}
      {{ replyCount }} {{ replyWord(replyCount) }}
    </button>

    <div v-if="comment.replies?.length" v-show="repliesOpen" class="replies">
      <CommentCard
        v-for="reply in comment.replies"
        :key="reply.id"
        :comment="reply"
        :depth="depth + 1"
      />
    </div>
  </article>
</template>

<style scoped>
.comment {
  min-width: 0;
}

.comment.root + .comment.root {
  margin-top: 32px;
}

.comment.nested {
  margin-top: 20px;
}

.comment.indented {
  margin-left: 30px;
}

.comment-head {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 8px 14px 8px 10px;
  background: #f1f3f7;
}

.avatar {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: #3b3f63;
  font-size: 12px;
  font-weight: 700;
  flex: 0 0 auto;
}

.meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
  flex: 1;
}

.meta-top {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 2px 10px;
}

.name {
  color: #1f2140;
  font-size: 15px;
  font-weight: 700;
  text-decoration: none;
  overflow-wrap: anywhere;
}

a.name:hover {
  color: #5b5bd6;
  text-decoration: underline;
}

time,
.email {
  color: #6f7488;
  font-size: 12px;
}

time {
  white-space: nowrap;
}

.email {
  overflow-wrap: anywhere;
}

svg {
  flex: 0 0 auto;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.reply {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex: 0 0 auto;
  border: 0;
  padding: 6px 4px;
  background: transparent;
  color: #5f6480;
  cursor: pointer;
  font: inherit;
  font-size: 13px;
  transition: color 0.15s;
}

.reply:hover {
  color: #5b5bd6;
}

.quote {
  margin: 16px 0 0;
  padding: 2px 0 2px 10px;
  border-left: 2px solid #b9bde0;
  color: #5d6278;
  font-size: 13px;
  line-height: 1.6;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.text {
  margin: 14px 0 0;
  color: #33364d;
  font-size: 14px;
  line-height: 1.7;
  white-space: pre-line;
  overflow-wrap: anywhere;
}

.text :deep(a) {
  color: #5b5bd6;
}

.text :deep(code) {
  padding: 1px 5px;
  background: #f1f3f7;
  font-size: 0.92em;
}

.attachment {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  max-width: 100%;
  margin-top: 12px;
  color: #4d5170;
  font-size: 13px;
  overflow-wrap: anywhere;
}

.thumb,
.file {
  width: 48px;
  height: 36px;
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  background: #ececf9;
  color: #4a4aa8;
  font-size: 11px;
  font-weight: 700;
}

.toggle-replies {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 12px;
  border: 0;
  padding: 0;
  background: transparent;
  color: #5b5bd6;
  cursor: pointer;
  font: inherit;
  font-size: 13px;
}

.toggle-replies svg {
  transition: transform 0.15s;
}

.toggle-replies svg.closed {
  transform: rotate(-90deg);
}

@media (max-width: 640px) {
  .comment.indented {
    margin-left: 12px;
  }

  .comment-head {
    gap: 10px;
    padding: 8px;
  }

  .avatar {
    width: 32px;
    height: 32px;
    font-size: 11px;
  }

  .reply span {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
  }

  .reply svg {
    width: 18px;
    height: 18px;
  }
}
</style>
