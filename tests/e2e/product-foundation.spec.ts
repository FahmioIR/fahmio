import { expect, test } from "@playwright/test";

test("product foundation exposes the role entry and curriculum structure", async ({
  page,
}) => {
  await page.goto("/login");
  await expect(page.getByRole("heading", { name: /مسیرت را/ })).toBeVisible();
  await expect(page.getByRole("link", { name: "ادامه به مسیر دانش‌آموز" })).toBeVisible();
  await expect(page.getByRole("link", { name: "ادامه به مسیر معلم" })).toBeVisible();

  await page.goto("/curriculum");
  await expect(page.getByRole("heading", { name: "ابتدایی دورهٔ اول" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "متوسطهٔ دوم" })).toBeVisible();
  await expect(page.getByText(/محتوای فعال فعلی: ریاضی پایهٔ هشتم/)).toBeVisible();
});

test("product foundation exposes student, teacher and how-it-works routes", async ({
  page,
}) => {
  await page.goto("/student");
  await expect(page.getByText("مسیر دانش‌آموز", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "پایهٔ ۸" })).toBeVisible();

  await page.goto("/teacher");
  await expect(page.getByText("مسیر معلم", { exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "باز کردن Teacher Review فعلی" })).toBeVisible();

  await page.goto("/how-it-works");
  await expect(
    page.getByRole("heading", { name: /از «کجای مسیر هستی؟»/ }),
  ).toBeVisible();
  await expect(page.getByRole("heading", { name: "ارزیابی تشخیصی" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "نظارت و تصمیم معلم" })).toBeVisible();

  await page.goto("/how-it-works/student");
  await expect(
    page.getByRole("heading", { name: /یک مسیر شخصی/ }),
  ).toBeVisible();

  await page.goto("/how-it-works/teacher");
  await expect(
    page.getByRole("heading", { name: /کدام مهارت نیاز به مداخله دارد/ }),
  ).toBeVisible();
});

test("global founder signature links Amir Motefaker and Fahmio", async ({ page }) => {
  await page.goto("/student");

  await expect(page.getByRole("link", { name: "امیر متفکر" })).toHaveAttribute(
    "href",
    "https://amirmotefaker.ir/",
  );

  await expect(page.getByRole("link", { name: "فهمیو", exact: true }).last()).toHaveAttribute(
    "href",
    "https://fahmio.ir/",
  );
});
