<template>
  <svg
    class="app-icon"
    width="20"
    height="20"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.65"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path
      v-for="(path, index) in paths[name] || paths.book"
      :key="index"
      :d="path"
    />
  </svg>
</template>
<script setup>
defineProps({ name: { type: String, default: "book" } });
const paths = {
  home: ["m3 10 9-7 9 7", "M5 9v11h5v-6h4v6h5V9"],
  library: ["M4 4h4v16H4z", "M8 7h5v13H8z", "m15 5 4-1 4 15-4 1z"],
  book: [
    "M4 3h15a1 1 0 0 1 1 1v16H6a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3",
    "M7 3v13",
    "M3 17a3 3 0 0 1 3-1h14",
    "M11 7h5",
    "M11 10h4",
  ],
  chat: [
    "M21 11a8 8 0 0 1-8 8H6l-4 3V11a9 9 0 0 1 19 0Z",
    "M7 10h10",
    "M7 14h6",
  ],
  users: [
    "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2",
    "M9 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8",
    "M22 21v-2a4 4 0 0 0-3-3.87",
    "M16 3.13a4 4 0 0 1 0 7.75",
  ],
  arrow: ["M4 12h16", "m14 6 6 6-6 6"],
  plus: ["M12 5v14", "M5 12h14"],
  help: [
    "M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20",
    "M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3",
    "M12 17h.01",
  ],
  close: ["m6 6 12 12", "M6 18 18 6"],
  chevron: ["m9 5 7 7-7 7"],
  pen: ["m16 3 5 5-12 12-6 1 1-6L16 3Z", "m13 6 5 5"],
  trash: ["M3 6h18", "M9 6V3h6v3", "m5 6 1 15h12l1-15", "M10 10v7", "M14 10v7"],
  note: ["M4 3h16v12l-5 6H4V3Z", "M15 21v-6h5", "M8 8h8", "M8 12h5"],
  sparkle: ["m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3Z"],
  calendar: [
    "M4 5h16v16H4z",
    "M8 3v4",
    "M16 3v4",
    "M4 11h16",
    "M8 15h2",
    "M14 15h2",
  ],
  check: ["m5 12 4 4L19 6"],
  search: ["M10.5 3a7.5 7.5 0 1 0 0 15 7.5 7.5 0 0 0 0-15", "m16 16 5 5"],
};
</script>
