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
  hideHeader: {
    type: Boolean,
    default: false,
  },
});

const repliesOpen = ref(true);

function countReplies(comment) {
  return (comment.replies || []).reduce(
    (total, reply) => total + 1 + countReplies(reply),
    0,
  );
}

const replyCount = computed(() => countReplies(props.comment));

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
  <article class="comment" :class="{ nested: depth > 0 }">
    <header v-if="!hideHeader" class="comment-head">
      <div class="avatar" aria-hidden="true">{{ initials(comment.userName) }}</div>
      <div class="meta">
        <a
          v-if="comment.homePage"
          class="name"
          :href="comment.homePage"
          target="_blank"
          rel="noreferrer"
        >
          {{ comment.userName }}
        </a>
        <span v-else class="name">{{ comment.userName }}</span>
        <span class="email">{{ comment.email }}</span>
        <time :datetime="comment.createdAt">{{ formatDate(comment.createdAt) }}</time>
      </div>
      <button class="reply" type="button">Ответить</button>
    </header>

    <blockquote v-if="comment.quote" class="quote" :class="{ plain: hideHeader }">{{ comment.quote }}</blockquote>
    <p class="text" :class="{ plain: hideHeader }" v-html="comment.text"></p>

    <div v-if="comment.attachment" class="attachment" :class="{ plain: hideHeader }">
      <span v-if="comment.attachment.type === 'image'" class="thumb">IMG</span>
      <span v-else class="file">TXT</span>
      <span>{{ comment.attachment.name }}</span>
    </div>

    <button
      v-if="replyCount"
      class="toggle-replies"
      :class="{ plain: hideHeader }"
      type="button"
      :aria-expanded="repliesOpen"
      @click="repliesOpen = !repliesOpen"
    >
      {{ repliesOpen ? "Свернуть" : "Показать" }}
      {{ replyCount }} {{ replyWord(replyCount) }}
    </button>

    <div v-if="comment.replies?.length && repliesOpen" class="replies">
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
  padding: 16px 0 4px;
}

.comment.nested {
  margin-left: 28px;
  padding-left: 16px;
  border-left: 2px solid #e4e8f0;
}

.comment-head {
  display: flex;
  align-items: center;
  gap: 12px;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: #d9e2f2;
  color: #31415f;
  font-size: 12px;
  font-weight: 700;
  flex: 0 0 auto;
}

.meta {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 8px 12px;
  min-width: 0;
  flex: 1;
}

.name {
  color: #1d2433;
  font-weight: 700;
  text-decoration: none;
}

.email,
time {
  color: #7b8498;
  font-size: 13px;
}

.reply {
  margin-left: auto;
  border: 0;
  background: transparent;
  color: #3d6fd8;
  cursor: pointer;
  font: inherit;
}

.quote {
  margin: 12px 0 0 52px;
  padding: 8px 12px;
  border-left: 3px solid #c5d0e6;
  color: #5c667a;
  background: #f6f8fc;
}

.text {
  margin: 10px 0 0 52px;
  color: #3a4356;
  line-height: 1.55;
  overflow-wrap: anywhere;
}

.text :deep(a) {
  color: #3d6fd8;
}

.text :deep(code) {
  padding: 1px 5px;
  border-radius: 4px;
  background: #eef2f8;
  font-size: 0.92em;
}

.attachment {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin: 12px 0 0 52px;
  color: #4d5870;
  font-size: 13px;
}

.thumb,
.file {
  width: 48px;
  height: 36px;
  border-radius: 6px;
  display: grid;
  place-items: center;
  background: #e7edf8;
  color: #31415f;
  font-size: 11px;
  font-weight: 700;
}

.quote.plain,
.text.plain,
.attachment.plain {
  margin-left: 0;
}

.toggle-replies {
  display: block;
  width: fit-content;
  margin: 10px 0 0 52px;
  border: 0;
  padding: 0;
  background: transparent;
  color: #3d6fd8;
  cursor: pointer;
  font: inherit;
  font-size: 13px;
}

.toggle-replies.plain {
  margin-left: 0;
}

.replies {
  margin-top: 4px;
}

@media (max-width: 720px) {
  .comment.nested {
    margin-left: 12px;
    padding-left: 10px;
  }

  .quote,
  .text,
  .attachment,
  .toggle-replies {
    margin-left: 0;
  }

  .comment-head {
    align-items: flex-start;
  }

  .reply {
    margin-left: 0;
  }
}
</style>
