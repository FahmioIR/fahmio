import { expect, test } from "@playwright/test";

test("M4.0 tutor asks a Socratic question without revealing an answer", async ({
  page,
}) => {
  await page.goto("/tutor");

  await expect(
    page.getByRole("heading", {
      name: "با سؤال درست، خودت به جواب برس",
      exact: true,
    })
  ).toBeVisible();

  await expect(
    page.getByRole("navigation", { name: "مسیر یادگیری دانش‌آموز" })
  ).toBeVisible();

  await expect(
    page.getByText("راهنما برای کمک آموزشی طراحی شده و پاسخ نهایی را مستقیم آشکار نمی‌کند.", {
      exact: true,
    })
  ).toBeVisible();

  await page.getByTestId("evidence").selectOption("incorrect");
  await page.getByTestId("ask-tutor").click();

  const response = page.getByTestId("tutor-response");
  await expect(response).toBeVisible();
  await expect(response).toContainText(
    "پاسخ نهایی مستقیم نمایش داده نمی‌شود؛ هدف، کمک به فکر کردن و رسیدن به پاسخ است."
  );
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
