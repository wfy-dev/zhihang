import { expect, test, type Page } from '@playwright/test'

const requiredEnv = (key: string): string => {
  const value = process.env[key]?.trim()
  if (!value) {
    throw new Error(`Missing required environment variable: ${key}`)
  }
  return value
}

const loginAsJobseeker = async (page: Page) => {
  const account = requiredEnv('JOBSEEKER_ACCOUNT')
  const password = requiredEnv('JOBSEEKER_PASSWORD')

  await page.goto('/login')
  await page.getByPlaceholder('请输入账号', { exact: true }).fill(account)
  await page.getByPlaceholder('请输入密码', { exact: true }).fill(password)
  await page.getByRole('button', { name: '进入系统' }).click()
}

test('jobseeker critical flow: login and core page navigation', async ({ page }) => {
  await loginAsJobseeker(page)

  await expect(page).toHaveURL(/\/app\/home$/)
  await expect(page.getByRole('heading', { level: 2, name: '首页仪表盘' })).toBeVisible()
  await expect(page.getByRole('heading', { level: 3, name: '求职驾驶舱' })).toBeVisible()

  await page.locator('.el-menu-item:has-text("岗位投递")').click()
  await expect(page).toHaveURL(/\/app\/jobs$/)
  await expect(page.getByText('岗位列表')).toBeVisible()
  await expect(page.getByText('我的投递记录')).toBeVisible()

  await page.locator('.el-menu-item:has-text("学习推荐")').click()
  await expect(page).toHaveURL(/\/app\/learning$/)
  await expect(page.getByRole('button', { name: '生成推荐' })).toBeVisible()

  await page.locator('.el-menu-item:has-text("简历与画像")').click()
  await expect(page).toHaveURL(/\/app\/profile$/)
  await expect(page.getByText('简历解析与画像编辑')).toBeVisible()
})

test('jobseeker business actions: jobs filter, detail, and favorite toggle', async ({ page }) => {
  await loginAsJobseeker(page)

  await page.locator('.el-menu-item:has-text("岗位投递")').click()
  await expect(page).toHaveURL(/\/app\/jobs$/)
  await expect(page.getByText('岗位列表')).toBeVisible()

  await page.getByPlaceholder('岗位名/公司名', { exact: true }).fill('开发')
  await page.getByRole('button', { name: '筛选' }).click()
  await expect(page.getByPlaceholder('岗位名/公司名', { exact: true })).toHaveValue('开发')
  await expect(page.getByText('岗位列表')).toBeVisible()

  const firstRow = page.locator('tbody tr').first()
  await expect(firstRow).toBeVisible()

  await firstRow.getByRole('button', { name: '详情' }).click()
  await expect(page.getByText('岗位详情')).toBeVisible()
  await page.keyboard.press('Escape')

  const favoriteButton = firstRow.getByRole('button', { name: /收藏|取消收藏/ })
  const originalText = (await favoriteButton.innerText()).trim()
  await favoriteButton.click()

  const expectedText = originalText.includes('取消收藏') ? '收藏' : '取消收藏'
  await expect(firstRow.getByRole('button', { name: expectedText })).toBeVisible()

  await expect(firstRow.getByRole('button', { name: /立即投递|已投递/ })).toBeVisible()
})
