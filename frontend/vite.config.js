import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Vite ist der Dev-Server + Build-Tool fürs Frontend.
// Der Dev-Server läuft auf Port 5173; das Backend auf 8000 (siehe api.js).
export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // im Docker-Container erreichbar machen (0.0.0.0)
    port: 5173,
  },
});
