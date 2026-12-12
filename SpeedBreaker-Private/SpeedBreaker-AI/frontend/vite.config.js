import tailwind from "@tailwindcss/vite";
export default {
  plugins: [tailwind()],
  server: {
    proxy: {
      "/api": "http://127.0.0.1:7860",
      "/health": "http://127.0.0.1:7860",
    },
  },
};
