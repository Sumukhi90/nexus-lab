import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  timeout: 90_000,
  use: {
    baseURL: "http://127.0.0.1:5175",
    screenshot: "only-on-failure",
  },
  webServer: [
    {
      command: "..\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8021",
      cwd: "..",
      url: "http://127.0.0.1:8021/api/v1/health",
      reuseExistingServer: false,
      env: {
        DATABASE_URL: "sqlite:///./qa_e2e.db",
        CORS_ORIGINS: "http://127.0.0.1:5175",
        COOKIE_SECURE: "false",
      },
    },
    {
      command: "npm run dev -- --host 127.0.0.1 --port 5175",
      cwd: ".",
      url: "http://127.0.0.1:5175",
      reuseExistingServer: false,
      env: {
        VITE_API_URL: "http://127.0.0.1:8021",
      },
    },
  ],
});
