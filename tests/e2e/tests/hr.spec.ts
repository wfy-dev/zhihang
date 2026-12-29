import { expect, test, type Page } from '@playwright/test'

const requiredEnv = (key: string): string => {
  const value = process.env[key]?.trim()
  if (!value) {
    throw new Error(`Missing required environment variable: ${key}`)
  }
  return value
}

const loginAsHr = async (page: Page) => {
  const account = requiredEnv('HR_ACCOUNT')
  const password = requiredEnv('HR_PASSWORD')

  await page.goto('/login')
  await page.getByPlaceholder('请输入账号', { exact: true }).fill(account)
  await page.getByPlaceholder('请输入密码', { exact: true }).fill(password)
  await page.getByRole('button', { name: '进入HR系统' }).click()
}

test('hr critical flow: login and key dashboard transitions', async ({ page }) => {
  await loginAsHr(page)

  await expect(page).toHaveURL(/\/recruit$/)
  await expect(page.getByRole('heading', { level: 2, name: '招聘管理' })).toBeVisible()
  await expect(page.getByText('招聘驾驶舱')).toBeVisible()
  const customJobTitle = `[e2e] 新建岗位 ${Date.now()}`
  await page.getByPlaceholder('如：后端开发工程师', { exact: true }).fill(customJobTitle)
  await page.getByPlaceholder('如：后端开发', { exact: true }).fill('后端开发')
  await page.getByPlaceholder('如：上海', { exact: true }).fill('上海')
  await page.getByRole('button', { name: '发布岗位' }).click()

  const createdJobRow = page.locator('tbody tr').filter({ hasText: customJobTitle }).first()
  await expect(createdJobRow).toBeVisible()

  await page.locator('.el-menu-item:has-text("AI训练中心")').click()
  await expect(page).toHaveURL(/\/ai-training$/)
  await expect(page.getByRole('heading', { level: 2, name: 'AI训练中心' })).toBeVisible()
  await expect(page.getByText('AI 训练中心')).toBeVisible()
  const customTodoTitle = `[e2e] 训练待办 ${Date.now()}`
  await page.getByPlaceholder('如：复盘本周拒绝样本').fill(customTodoTitle)
  await page.getByRole('button', { name: '创建' }).click()
  const customTodoRow = page.locator('tbody tr').filter({ hasText: customTodoTitle }).first()
  await expect(customTodoRow).toBeVisible()
  await customTodoRow.getByRole('button', { name: '标记完成' }).click()
  await expect(customTodoRow.getByRole('button', { name: '恢复待办' })).toBeVisible()

  await page.locator('.el-menu-item:has-text("招聘效果分析")').click()
  await expect(page).toHaveURL(/\/effect$/)
  await expect(page.getByRole('heading', { level: 2, name: '招聘效果分析' })).toBeVisible()
  await expect(page.getByText('招聘效果总览')).toBeVisible()
  await expect(page.getByText('招聘漏斗')).toBeVisible()
})
