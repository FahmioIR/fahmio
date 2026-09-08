import { expect, test } from "@playwright/test";

test("M3.5 practice slice resolves an item and records synthetic evidence", async ({
  page
}) => {
  await page.goto("/practice");

  await expect(
    page.getByText("تمرین تطبیقی فهمیو", { exact: true })
  ).toBeVisible();

  await expect(
    page.getByText("مرحلهٔ تمرین تطبیقی", { exact: true })
  ).toBeVisible();

  await expect(
    page.getByRole("navigation", { name: "مسیر یادگیری دانش‌آموز" })
  ).toBeVisible();

  await page.getByTestId("start-practice").click();

  await expect(
    page.getByTestId("diagnostic-prompt")
  ).toBeVisible();

  await expect(
    page.getByTestId("persistence-backend")
  ).toHaveText("حافظه");

  await expect(
    page.getByTestId("item-resolution")
  ).toContainText("IR-MATH-G۸-DIAG");

  await page.getByTestId("practice-option-0").click();
  await page.getByTestId("submit-practice").click();

  await expect(
    page.getByTestId("practice-result")
  ).toBeVisible();

  await expect(
    page.getByText(/این بخش هنوز برای استفادهٔ واقعی دانش‌آموز فعال نشده است/)
  ).toBeVisible();

  await expect(
    page.getByText(/برای تصمیم‌های پرریسک طراحی نشده است/)
  ).toBeVisible();
});

test("M3.5 resolver exposes the one-item catalog limitation honestly", async ({
  page
}) => {
  await page.goto("/practice");
  await page.getByTestId("start-practice").click();

  const resolution = page.getByTestId("item-resolution");
  await expect(resolution).toBeVisible();
  await expect(resolution).toContainText("آیتم‌های نامزد: ۱");
  await expect(resolution).toContainText("گونهٔ متفاوت: خیر");
});
