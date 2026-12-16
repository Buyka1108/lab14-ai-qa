# Ажил 3 — Playwright Self-healing

## AI мэдээлэл

- AI: Claude
- Загвар: Sonnet 5.5 Medium
- Огноо: 2026-12-17

## Prompt

Та Playwright автоматжуулсан тестийн инженер гэж үзье.

Анхны HTML хувилбарын нэвтрэх товч:

<button id="loginBtn" type="submit">Нэвтрэх</button>

Анхны Playwright локатор:

await page.locator('#loginBtn').click();

UI шинэчлэгдсэний дараа дараах HTML бүтэцтэй болсон.

<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>

Хуучин #loginBtn локатор шинэ HTML дээр
TimeoutError алдаа өгч байна.

ДААЛГАВАР:

1. Тест яагаад эвдэрснийг тайлбарла.
2. Шинэ DOM бүтцэд үндэслэн нэвтрэх товчийг
   олох self-healing локатор санал болго.
3. Боломжит 3 локатор санал болго.
4. Локатор бүрийн confidence score-ийг
   0-100% хооронд үнэлж, үндэслэлээ тайлбарла.
5. Хамгийн тохиромжтой DOM/CSS локаторыг сонго.
6. Playwright TypeScript тестийн код өг.
7. HTML файлыг өөрчлөхгүй.
8. Анхны эвдэрсэн тестийг устгахгүй.
9. Confidence score нь хэмжсэн бодит үзүүлэлт
   биш, AI-ийн таамагласан үнэлгээ гэдгийг тэмдэглэ.
10. Хариултыг монгол хэлээр өг.

## AI-ийн түүхий хариулт

Санал болгох локаторуудаа бодит хөтөч дээр шалгахын тулд өгсөн HTML-ийг хуулбарлан тест бичиж ажиллуулна.

Шинэ товчийг олох DOM/CSS локатороор `form.auth-form button[type="submit"]`-ийг санал болгож байна. Playwright дээр туршихад **4 тест давж, `#loginBtn` ашигласан анхны тест л TimeoutError өгч унасан**.

## 1. Тест яагаад эвдэрсэн бэ

UI шинэчлэхэд товчны `id="loginBtn"` атрибут алга болж, оронд нь `class="btn btn-primary"` орсон. `#loginBtn` зөвхөн `id`-аар хайдаг тул нэг ч элемент олдохгүй. `click()` элемент гарч ирэхийг хүлээсээр хугацаа дуусаж TimeoutError өгдөг.

Товчны текст (`Нэвтрэх`) болон `type="submit"` хэвээр үлдсэн тул шинэ локаторыг эдгээрт тулгуурлана.

## 2–4. Гурван локатор

| № | Локатор | Confidence* | Үндэслэл | Эрсдэл |
|---|---|---|---|---|
| 1 | `getByRole('button', { name: 'Нэвтрэх', exact: true })` | **95%** | Хэрэглэгчид харагдах үүрэг, нэрээр хайдаг тул DOM, class өөрчлөгдөхөд тэсвэртэй | Текст солих, орчуулахад эвдэрнэ |
| 2 | `form.auth-form button[type="submit"]` | **88%** | Формын бүтэц, товчны үүрэгт тулгуурладаг, текстээс хамаарахгүй | `auth-form` class солигдох эсвэл хоёр дахь submit товч нэмэгдвэл эвдэрнэ |
| 3 | `button.btn-primary:has-text("Нэвтрэх")` | **60%** | Одоо яг нэг элемент олно | `btn-primary` нь загварын class тул дизайн өөрчлөхөд амархан солигдоно |

\* **Confidence score нь хэмжсэн бодит үзүүлэлт биш, AI-ийн таамагласан үнэлгээ.** Туршилтаар гурвуулаа одоогийн HTML дээр яг нэг элемент олохыг л баталсан. Ирээдүйд хэр тэсвэртэй байхыг хэмжээгүй.

## 5. Сонголт

DOM/CSS локаторуудаас **№2**-ыг сонголоо. Хэрэв CSS байх шаардлагагүй бол би №1-ийг илүүд үзнэ. Playwright ч өөрөө role локаторыг зөвлөдөг.

## 6. TypeScript код

Үндсэн тест:

```ts
await page.locator('input[name="user_email"]').fill('student@example.com');
await page.locator('input[name="user_password"]').fill('Passw0rd1');

const loginButton = await findLoginButton(page, testInfo);
await expect(loginButton).toHaveText('Нэвтрэх');
await loginButton.click();
```

Playwright-д self-healing функц бэлэн байдаггүй тул `self-healing.ts` файлд өөрөө бичсэн:

- `#loginBtn` → №2 → №1 → №3 дарааллаар туршина.
- Яг нэг харагдах элемент олсон локаторыг л хүлээж авна.
- Нөөц локатор ашиглавал анхааруулга хэвлэж, тайланд `self-healed` гэж тэмдэглэнэ. Ингэснээр эвдрэл чимээгүй нуугдахгүй.

Бүтэн тестэд товч дарсны дараа форм үнэхээр илгээгдсэнийг мөн шалгадаг.

## Ажиллуулах

Zip файлыг задлаад:

```bash
npm i -D @playwright/test
npx playwright install chromium
npx playwright test
```

`login.original.spec.ts` дотор анхны локаторыг өөрчлөлгүй үлдээсэн тул тэр тест **унасаар байх нь хэвийн**. HTML-ийг өөрчлөөгүй, таны өгсөн кодыг `login-v2.html` болгон хуулсан.

**Хөгжүүлэгчид өгөх зөвлөмж:** товчинд `data-testid="login-button"` нэмбэл локатор хамгийн тогтвортой болно. Мөн формд `method` заагаагүй тул JavaScript-гүй бол GET-ээр илгээгдэж, нууц үг URL-д орно. Үүнийг алдаа болгон бүртгэх нь зүйтэй.