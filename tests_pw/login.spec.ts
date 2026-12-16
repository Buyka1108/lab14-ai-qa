
import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// HTML файлын URL үүсгэх
const pageUrl = (name: string) =>
  pathToFileURL(path.resolve(__dirname, '..', name)).href;

// HTML хувилбар сонгох
const DEMO = process.env.DEMO ?? 'demo-v1.html';

// 1. Анхны ID локатортой тест
test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// 2. AI-ийн санал болгосон self-healing локатор
test('self-healing локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));

  const loginButton = page.locator(
    'form.auth-form button[type="submit"]'
  );

  await expect(loginButton).toHaveCount(1);
  await expect(loginButton).toBeVisible();
  await expect(loginButton).toHaveText('Нэвтрэх');

  await loginButton.click();
});

// 3. Semantic локатортой тест
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));

  const loginButton = page.getByRole('button', {
    name: 'Нэвтрэх'
  });

  await expect(loginButton).toHaveCount(1);
  await expect(loginButton).toBeVisible();

  await loginButton.click();
});
