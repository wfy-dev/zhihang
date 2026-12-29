import { defineConfig, devices } from '@playwright/test'

const shouldStartServers = process.env.E2E_START_SERVERS !== 'false'

const jobseekerBaseUrl = process.env.JOBSEEKER_BASE_URL || 'http://127.0.0.1:5173'
const hrBaseUrl = process.env.HR_BASE_URL || 'http://127.0.0.1:5174'

export default defineConfig({
  testDir: './tests',
  fullyParallel: false,
  workers: 1,
  timeout: 90_000,
  expect: {
    timeout: 10_000,
  },
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    viewport: { width: 1440, height: 900 },
  },
  projects: [
    {
      name: 'jobseeker',
      testMatch: /jobseeker\.spec\.ts/,
      use: {
        ...devices['Desktop Chrome'],
        baseURL: jobseekerBaseUrl,
      },
    },
    {
      name: 'hr',
      testMatch: /hr\.spec\.ts/,
      use: {
        ...devices['Desktop Chrome'],
        baseURL: hrBaseUrl,
      },
    },
  ],
  webServer: shouldStartServers
    ? [
        {
          command: 'pnpm --dir ../../apps/web-jobseeker dev --host 127.0.0.1 --port 5173',
          url: `${jobseekerBaseUrl}/login`,
          reuseExistingServer: !process.env.CI,
          timeout: 120_000,
        },
        {
          command: 'pnpm --dir ../../apps/web-hr dev --host 127.0.0.1 --port 5174',
          url: `${hrBaseUrl}/login`,
          reuseExistingServer: !process.env.CI,
          timeout: 120_000,
        },
      ]
    : undefined,
})
