import { expect, test } from "@playwright/test";

test("M4.0 tutor asks a Socratic question without revealing an answer", async ({
  page,
}) => {
  await page.goto("/tutor");

  await expect(
    page.getByRole("heading", { name: "راهنمای سقراطی فهمیو", exact: true })
  ).toBeVisible();
  await expect(page.getByText(/مدل زبانی متصل نیست/)).toBeVisible();

  await page.getByTestId("evidence").selectOption("incorrect");
  await page.getByTestId("ask-tutor").click();

  const response = page.getByTestId("tutor-response");
  await expect(response).toBeVisible();
  await expect(response).toContainText("پاسخ نهایی آشکار نمی‌شود");
  await expect(response).toContainText("مدل زبانی غیرفعال");
  await expect(response).toContainText("مناسب استفادهٔ تولیدی: خیر");
});

test("M4.0 tutor escalates hint scaffolding deterministically", async ({ page }) => {
  await page.goto("/tutor");
  await page.getByTestId("hint-level").selectOption("3");
  await page.getByTestId("ask-tutor").click();

  const response = page.getByTestId("tutor-response");
  await expect(response).toBeVisible();
  await expect(response).toContainText("hint");
  await expect(response).toContainText(/سه بخش/);
});
