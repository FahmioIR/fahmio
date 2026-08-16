import { expect, test } from "@playwright/test";

test("M4.0 tutor asks a Socratic question without revealing an answer", async ({
  page,
}) => {
  await page.goto("/tutor");

  await expect(page.getByRole("heading", { name: /راهنمای سقراطی Fahmio/ })).toBeVisible();
  await expect(page.getByText(/مدل زبانی متصل نیست/)).toBeVisible();

  await page.getByTestId("evidence").selectOption("incorrect");
  await page.getByTestId("ask-tutor").click();

  const response = page.getByTestId("tutor-response");
  await expect(response).toBeVisible();
  await expect(response).toContainText("m4-socratic-tutor-0.1");
  await expect(response).toContainText("answer_revealed=false");
  await expect(response).toContainText("llm_provider=none");
  await expect(response).toContainText("production_eligible=false");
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
