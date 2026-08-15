import { expect, test } from "@playwright/test";

test("M3.5 practice slice resolves an item and records synthetic evidence", async ({
  page
}) => {
  await page.goto("/practice");

  await expect(
    page.getByText("تمرین تطبیقی Learning Twin")
  ).toBeVisible();

  await expect(
    page.getByText(
      "M3.5 • اتصال runtime امن • فقط داده آزمایشی",
      { exact: true }
    )
  ).toBeVisible();

  await page.getByTestId("start-practice").click();

  await expect(
    page.getByTestId("diagnostic-prompt")
  ).toBeVisible();

  await expect(
    page.getByTestId("persistence-backend")
  ).toHaveText("memory");

  await expect(
    page.getByTestId("item-resolution")
  ).toContainText("IR-MATH-G8-DIAG");

  await page.getByTestId("practice-option-0").click();
  await page.getByTestId("submit-practice").click();

  await expect(
    page.getByTestId("practice-result")
  ).toBeVisible();

  await expect(
    page.getByText(/production eligible: NO/)
  ).toBeVisible();
});

test("M3.5 resolver exposes the one-item catalog limitation honestly", async ({
  page
}) => {
  await page.goto("/practice");
  await page.getByTestId("start-practice").click();

  const resolution = page.getByTestId("item-resolution");
  await expect(resolution).toBeVisible();
  await expect(resolution).toContainText("candidate items: 1");
  await expect(resolution).toContainText("distinct: NO");
});
