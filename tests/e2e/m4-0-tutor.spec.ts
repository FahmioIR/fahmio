import { expect, test } from "@playwright/test";

test("Tutor loads persisted learner context and preserves adaptive gating", async ({
  page,
}) => {
  await page.goto("/tutor");

  await expect(
    page.getByRole("navigation", { name: "مسیر یادگیری دانش‌آموز" })
  ).toBeVisible();

  await expect(
    page.getByRole("heading", {
      name: "راهنمایی بر اساس مسیر واقعی یادگیری تو",
      exact: true,
    })
  ).toBeVisible();

  await expect(page.locator("body")).not.toContainText("demo-misconception");
  await expect(page.locator("body")).not.toContainText("IR-MATH-G8-NUM-004");

  const askButton = page.getByRole("button", {
    name: /راهنمایی بر اساس وضعیت من|در حال بررسی/,
  });

  await expect(askButton).toBeVisible();

  const disabled = await askButton.isDisabled();

  if (disabled) {
    await expect(page.getByText("تسلط فعلی", { exact: true })).toBeVisible();
    return;
  }

  await askButton.click();

  await expect(
    page.getByText("راهنمای فهمیو", { exact: true })
  ).toBeVisible();

  const tutorSection = page
    .getByText("راهنمای فهمیو", { exact: true })
    .locator("..");

  await expect(tutorSection).not.toContainText(/پاسخ نهایی مستقیم/);
});

test("Tutor no longer exposes fabricated local hint controls", async ({
  page,
}) => {
  await page.goto("/tutor");

  await expect(page.getByTestId("hint-level")).toHaveCount(0);
  await expect(page.getByTestId("evidence")).toHaveCount(0);

  await expect(
    page.getByRole("navigation", { name: "مسیر یادگیری دانش‌آموز" })
  ).toBeVisible();

  await expect(page.locator("body")).not.toContainText(
    "IR-MATH-G8-NUM-004"
  );

  await expect(page.locator("body")).not.toContainText(
    "demo-misconception"
  );
});
