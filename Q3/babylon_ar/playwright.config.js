import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './tests', testMatch: 'browser.spec.js', workers: 1, timeout: 60000,
  reporter: [['list'], ['json', { outputFile: '../validation/browser-test-results.json' }]],
  outputDir: '../validation/browser-artifacts',
  use: { baseURL: process.env.TEST_BASE_URL || 'http://127.0.0.1:5173', browserName: 'chromium', channel: 'chrome', headless: true, viewport: { width: 1440, height: 1060 }, launchOptions: { args: ['--enable-unsafe-swiftshader'] } },
  webServer: { command: process.env.TEST_BASE_URL ? 'node node_modules/vite/bin/vite.js preview --host 127.0.0.1 --port 4173 --strictPort' : 'node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5173 --strictPort', url: process.env.TEST_BASE_URL || 'http://127.0.0.1:5173', reuseExistingServer: true, timeout: 30000 },
});
