<template>
  <dialog
    ref="dialog"
    class="guide-dialog"
    aria-labelledby="guide-title"
    @click="closeOnBackdrop"
    @keydown.stop
  >
    <div class="guide-content">
      <header class="guide-head">
        <span class="section-eyebrow">A LITTLE GUIDE</span
        ><button class="icon-button" aria-label="使い方を閉じる" @click="close">
          <AppIcon name="close" />
        </button>
      </header>
      <h2 id="guide-title">あなたらしい一冊を、<br />ここから。</h2>
      <p class="guide-lead">
        予定も、アイデアも、好きなものも。<br />QuadTechoの楽しみ方は、とてもシンプル。
      </p>
      <ol class="guide-steps">
        <li>
          <span>01</span>
          <div>
            <h3>手帳をつくる</h3>
            <p>
              講義ノート、日記、やりたいこと。好きなタイトルで新しい一冊を。
            </p>
          </div>
          <AppIcon name="book" />
        </li>
        <li>
          <span>02</span>
          <div>
            <h3>自由に、書いて貼る</h3>
            <p>
              付箋を追加して、ドラッグで配置。シールや画像で自分らしく飾れます。
            </p>
          </div>
          <AppIcon name="pen" />
        </li>
        <li>
          <span>03</span>
          <div>
            <h3>みんなと、つながる</h3>
            <p>
              掲示板で手帳やひとことをシェア。サークルでは仲間と会話やシール交換を。
            </p>
          </div>
          <AppIcon name="users" />
        </li>
      </ol>
      <div class="guide-save-note">
        <AppIcon name="check" />
        <p>
          編集したら「ページ保存」を。<kbd>⌘ / Ctrl</kbd> +
          <kbd>S</kbd> でも保存できます。
        </p>
      </div>
      <button
        class="btn btn-save guide-start"
        @click="
          close();
          $emit('create');
        "
      >
        新しい手帳をつくる<AppIcon name="arrow" />
      </button>
      <button class="text-button guide-later" @click="close">
        まずは、ホームを見てみる
      </button>
    </div>
  </dialog>
</template>
<script setup>
import { ref } from "vue";
import AppIcon from "./AppIcon.vue";
defineEmits(["create"]);
const dialog = ref(null);
const open = () => {
  if (!dialog.value.open) dialog.value.showModal();
};
const close = () => dialog.value.close();
function closeOnBackdrop(event) {
  if (event.target !== dialog.value) return;
  const rect = dialog.value.getBoundingClientRect();
  if (
    event.clientX < rect.left ||
    event.clientX > rect.right ||
    event.clientY < rect.top ||
    event.clientY > rect.bottom
  )
    close();
}
defineExpose({ open });
</script>
