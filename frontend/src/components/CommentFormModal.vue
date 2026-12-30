<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["close", "submit"]);

const userName = ref("");
const email = ref("");
const homePage = ref("");
const captchaInput = ref("");
const text = ref("");
const file = ref(null);
const fileError = ref("");
const errors = ref({});
const previewOpen = ref(false);
const captchaCode = ref("");
const captchaCanvas = ref(null);
const textArea = ref(null);
const dialog = ref(null);

const previewHtml = computed(() => text.value);

function resetForm() {
  userName.value = "";
  email.value = "";
  homePage.value = "";
  captchaInput.value = "";
  text.value = "";
  file.value = null;
  fileError.value = "";
  errors.value = {};
  previewOpen.value = false;
}

function randomCaptcha() {
  const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  return Array.from({ length: 5 }, () => alphabet[Math.floor(Math.random() * alphabet.length)]).join("");
}

function drawCaptcha() {
  const canvas = captchaCanvas.value;
  if (!canvas) return;
  const context = canvas.getContext("2d");
  context.fillStyle = "#eef2f8";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.font = "bold 22px Segoe UI, sans-serif";
  context.fillStyle = "#31415f";
  context.fillText(captchaCode.value, 18, 30);
  context.strokeStyle = "#9aabc8";
  context.beginPath();
  context.moveTo(8, 12);
  context.lineTo(132, 34);
  context.stroke();
}

function refreshCaptcha() {
  captchaCode.value = randomCaptcha();
  captchaInput.value = "";
  nextTick(drawCaptcha);
}

function close() {
  emit("close");
}

function onKeydown(event) {
  if (event.key === "Escape" && props.open) close();
}

function wrapSelection(tag) {
  const field = textArea.value;
  if (!field) return;
  const start = field.selectionStart;
  const end = field.selectionEnd;
  const selected = text.value.slice(start, end) || "текст";
  const openTag = tag === "a" ? '<a href="" title="">' : `<${tag}>`;
  const closeTag = `</${tag}>`;
  text.value = `${text.value.slice(0, start)}${openTag}${selected}${closeTag}${text.value.slice(end)}`;
  nextTick(() => {
    field.focus();
    const cursor = start + openTag.length + selected.length + closeTag.length;
    field.setSelectionRange(cursor, cursor);
  });
}

function onFileChange(event) {
  const selected = event.target.files?.[0] || null;
  fileError.value = "";
  file.value = null;
  if (!selected) return;

  const name = selected.name.toLowerCase();
  const isImage = /\.(jpe?g|gif|png)$/.test(name);
  const isText = name.endsWith(".txt");
  if (!isImage && !isText) {
    fileError.value = "Можно приложить JPG, GIF, PNG или TXT.";
    event.target.value = "";
    return;
  }
  if (isText && selected.size > 100 * 1024) {
    fileError.value = "Текстовый файл не должен быть больше 100 КБ.";
    event.target.value = "";
    return;
  }
  file.value = selected;
}

function validate() {
  const nextErrors = {};
  if (!/^[A-Za-z0-9]+$/.test(userName.value)) {
    nextErrors.userName = "Только латинские буквы и цифры.";
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    nextErrors.email = "Укажите корректный e-mail.";
  }
  if (homePage.value && !/^https?:\/\/\S+$/i.test(homePage.value)) {
    nextErrors.homePage = "Укажите URL вида https://example.com.";
  }
  if (captchaInput.value.trim().toUpperCase() !== captchaCode.value) {
    nextErrors.captcha = "CAPTCHA введена неверно.";
  }
  if (!text.value.trim()) {
    nextErrors.text = "Введите текст комментария.";
  }
  errors.value = nextErrors;
  return Object.keys(nextErrors).length === 0 && !fileError.value;
}

function submit() {
  if (!validate()) {
    if (errors.value.captcha) refreshCaptcha();
    return;
  }

  const attachment = file.value
    ? {
        type: file.value.name.toLowerCase().endsWith(".txt") ? "text" : "image",
        name: file.value.name,
      }
    : undefined;

  emit("submit", {
    userName: userName.value,
    email: email.value,
    homePage: homePage.value,
    text: text.value,
    attachment,
  });
  resetForm();
}

watch(
  () => props.open,
  async (isOpen) => {
    document.body.style.overflow = isOpen ? "hidden" : "";
    if (!isOpen) return;
    resetForm();
    refreshCaptcha();
    await nextTick();
    dialog.value?.querySelector("input")?.focus();
  },
);

onMounted(() => window.addEventListener("keydown", onKeydown));
onBeforeUnmount(() => {
  window.removeEventListener("keydown", onKeydown);
  document.body.style.overflow = "";
});
</script>

<template>
  <div v-if="open" class="overlay" @click.self="close">
    <section
      ref="dialog"
      class="modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="comment-form-title"
    >
      <header class="modal-head">
        <h2 id="comment-form-title">Новый комментарий</h2>
        <button class="icon-button" type="button" aria-label="Закрыть" @click="close">×</button>
      </header>

      <form class="form" @submit.prevent="submit">
        <label>
          User Name
          <input v-model.trim="userName" name="userName" autocomplete="username" />
          <span v-if="errors.userName" class="error">{{ errors.userName }}</span>
        </label>

        <label>
          E-mail
          <input v-model.trim="email" name="email" type="email" autocomplete="email" />
          <span v-if="errors.email" class="error">{{ errors.email }}</span>
        </label>

        <label>
          Home page
          <input v-model.trim="homePage" name="homePage" placeholder="https://example.com" />
          <span v-if="errors.homePage" class="error">{{ errors.homePage }}</span>
        </label>

        <div class="captcha">
          <span>CAPTCHA</span>
          <div class="captcha-row">
            <canvas ref="captchaCanvas" width="150" height="44" aria-label="Изображение CAPTCHA"></canvas>
            <button class="ghost" type="button" @click="refreshCaptcha">Обновить</button>
          </div>
          <input v-model.trim="captchaInput" name="captcha" autocomplete="off" />
          <span v-if="errors.captcha" class="error">{{ errors.captcha }}</span>
        </div>

        <div class="toolbar" aria-label="HTML-теги">
          <button type="button" @click="wrapSelection('i')">[i]</button>
          <button type="button" @click="wrapSelection('strong')">[strong]</button>
          <button type="button" @click="wrapSelection('code')">[code]</button>
          <button type="button" @click="wrapSelection('a')">[a]</button>
        </div>

        <label>
          Text
          <textarea ref="textArea" v-model="text" name="text" rows="5"></textarea>
          <span v-if="errors.text" class="error">{{ errors.text }}</span>
        </label>

        <label>
          Файл
          <input type="file" accept=".jpg,.jpeg,.gif,.png,.txt" @change="onFileChange" />
          <span v-if="fileError" class="error">{{ fileError }}</span>
        </label>

        <button class="ghost preview-toggle" type="button" @click="previewOpen = !previewOpen">
          {{ previewOpen ? "Скрыть предпросмотр" : "Предпросмотр" }}
        </button>
        <div v-if="previewOpen" class="preview" v-html="previewHtml"></div>

        <div class="actions">
          <button class="ghost" type="button" @click="close">Отмена</button>
          <button class="primary" type="submit">Добавить</button>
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
  width: min(560px, 100%);
  max-height: calc(100vh - 40px);
  overflow: auto;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 18px 50px rgba(24, 32, 48, 0.2);
}

.modal-head,
.form,
.actions,
.captcha-row,
.toolbar {
  display: flex;
}

.modal-head {
  justify-content: space-between;
  align-items: center;
  padding: 18px 20px 0;
}

h2 {
  margin: 0;
  font-size: 22px;
}

.form {
  flex-direction: column;
  gap: 12px;
  padding: 16px 20px 20px;
}

label,
.captcha {
  display: flex;
  flex-direction: column;
  gap: 6px;
  color: #31415f;
  font-size: 14px;
  font-weight: 600;
}

input,
textarea {
  border: 1px solid #d5dcea;
  border-radius: 8px;
  padding: 8px 10px;
  font: inherit;
  font-weight: 400;
}

.captcha-row,
.toolbar,
.actions {
  gap: 8px;
  align-items: center;
}

.toolbar button,
.ghost,
.primary,
.icon-button {
  border-radius: 8px;
  cursor: pointer;
  font: inherit;
}

.toolbar button,
.ghost {
  border: 1px solid #d5dcea;
  padding: 6px 10px;
  background: #fff;
}

.primary {
  border: 0;
  padding: 8px 14px;
  background: #3d6fd8;
  color: #fff;
}

.icon-button {
  border: 0;
  background: transparent;
  font-size: 24px;
  line-height: 1;
}

.preview-toggle {
  align-self: flex-start;
}

.preview {
  padding: 10px 12px;
  border-radius: 8px;
  background: #f6f8fc;
  color: #3a4356;
  font-weight: 400;
}

.error {
  color: #b42318;
  font-weight: 400;
}

.actions {
  justify-content: flex-end;
  margin-top: 4px;
}
</style>
