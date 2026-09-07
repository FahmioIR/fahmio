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
  await expect(page.getByText(/گراف مهارت فعال فعلی: ریاضی پایهٔ هشتم/)).toBeVisible();
});

test("product foundation exposes student, teacher and how-it-works routes", async ({
  page,
}) => {
  await page.goto("/student");
  await expect(
    page.getByRole("heading", { name: "امروز فقط روی قدم بعدی تمرکز کن." }),
  ).toBeVisible();
  await expect(page.getByRole("link", { name: /ادامهٔ یادگیری/ })).toBeVisible();

  await page.goto("/teacher");
  await expect(
    page.getByRole("heading", { name: "سریع بفهم چه چیزی نیاز به توجه دارد." }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: /مشاهدهٔ موارد نیازمند توجه/ }),
  ).toBeVisible();

  await page.goto("/how-it-works");
  await expect(
    page.getByRole("heading", { name: /از برنامهٔ درسی و تشخیص تا مدل دانش‌آموز/ }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "چرخهٔ تطبیق؛ قدم‌به‌قدم" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "لایه‌های معماری یادگیری" }),
  ).toBeVisible();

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
test("public header menus resolve to dedicated explanatory pages", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("link", { name: "قابلیت‌ها", exact: true })).toHaveAttribute(
    "href",
    "/capabilities",
  );
  await expect(page.getByRole("link", { name: "برای معلم", exact: true }).first()).toHaveAttribute(
    "href",
    "/for-teachers",
  );
  await expect(page.getByRole("link", { name: "اعتماد آموزشی", exact: true })).toHaveAttribute(
    "href",
    "/learning-trust",
  );
  await expect(page.getByRole("link", { name: "پایگاه دانش", exact: true }).first()).toHaveAttribute(
    "href",
    "/knowledge",
  );
  await expect(page.getByRole("link", { name: "دانش‌آموز", exact: true })).toHaveAttribute(
    "href",
    "/for-students",
  );
  await expect(page.getByRole("link", { name: "معلم", exact: true }).first()).toHaveAttribute(
    "href",
    "/for-teachers",
  );
});

test("dedicated public education pages and knowledge article are available", async ({ page }) => {
  await page.goto("/capabilities");
  await expect(page.getByRole("heading", { name: /زیرساخت یادگیری تطبیقی/ })).toBeVisible();

  await page.goto("/for-students");
  await expect(page.getByText("فهمیو برای دانش‌آموز", { exact: true })).toBeVisible();

  await page.goto("/for-teachers");
  await expect(page.getByText("فهمیو برای معلم", { exact: true })).toBeVisible();

  await page.goto("/learning-trust");
  await expect(
    page.getByRole("heading", {
      name: /یک سیستم آموزشی هوشمند فقط وقتی ارزش دارد/,
    }),
  ).toBeVisible();

  await page.goto("/knowledge");
  await expect(page.getByRole("heading", { name: "مقاله‌های ویژه" })).toBeVisible();

  await page.goto("/knowledge/adaptive-learning-system");
  await expect(
    page.getByRole("heading", { name: "سیستم یادگیری تطبیقی چیست؟", exact: true }),
  ).toBeVisible();
  await expect(page.getByRole("heading", { name: "اجزای اصلی یک سیستم یادگیری تطبیقی" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "پرسش‌های متداول" })).toBeVisible();
});

test("curriculum exposes the Grade 1 1405-1406 source batch truthfully", async ({ page }) => {
  await page.goto("/curriculum");

  await expect(
    page.getByRole("heading", { name: "پایه اول، سال تحصیلی ۱۴۰۵–۱۴۰۶" }),
  ).toBeVisible();

  for (const title of ["آموزش قرآن", "فارسی", "نگارش فارسی", "ریاضی", "علوم تجربی"]) {
    await expect(page.getByRole("heading", { name: title, exact: true })).toBeVisible();
  }

  await expect(page.getByText("۵ کتاب از ۵ کتاب", { exact: true })).toBeVisible();
  const officialGradeOnePdfLinks = page.getByRole("link", {
    name: "PDF رسمی · مشاهده در منبع رسمی",
  });
  await expect(officialGradeOnePdfLinks).toHaveCount(5);

  const officialGradeOnePdfUrls = [
    "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C101.pdf",
    "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C103.pdf",
    "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C104.pdf",
    "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C105.pdf",
    "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C106.pdf",
  ];

  for (const [index, url] of officialGradeOnePdfUrls.entries()) {
    await expect(officialGradeOnePdfLinks.nth(index)).toHaveAttribute("href", url);
  }
});

test("homepage vNext exposes canonical curriculum and complete mobile discovery", async ({ page }) => {
  await page.goto("/");

  await expect(
    page.getByRole("link", { name: "برنامهٔ درسی", exact: true }).first(),
  ).toHaveAttribute("href", "/curriculum");

  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();

  const mobileNavigation = page.getByRole("navigation", { name: "ناوبری موبایل" });
  await expect(mobileNavigation).toBeVisible();

  await expect(
    mobileNavigation.getByRole("link", { name: "برای دانش‌آموز", exact: true }),
  ).toHaveAttribute("href", "/for-students");

  await expect(
    mobileNavigation.getByRole("link", { name: "برای معلم", exact: true }),
  ).toHaveAttribute("href", "/for-teachers");

  await expect(
    mobileNavigation.getByRole("link", { name: "برنامهٔ درسی", exact: true }),
  ).toHaveAttribute("href", "/curriculum");
});

test("global theme persists across public and runtime routes", async ({ page }) => {
  await page.goto("/capabilities");

  const themeToggle = page.getByRole("button", { name: "تغییر به حالت تاریک" });
  await expect(themeToggle).toBeVisible();
  await themeToggle.click();

  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect.poll(async () => page.evaluate(() => localStorage.getItem("fahmio-theme"))).toBe("dark");

  await page.goto("/curriculum");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");

  await page.goto("/learn");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");

  await page.goto("/learning-trust");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");

  const lightToggle = page.getByRole("button", { name: "تغییر به حالت روشن" });
  await expect(lightToggle).toBeVisible();
  await lightToggle.click();

  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
});

test("issue 128 keeps the public experience usable on narrow mobile viewports", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/");

  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  const mobileNavigation = page.getByRole("navigation", { name: "ناوبری موبایل" });
  await expect(mobileNavigation).toBeVisible();
  await expect(mobileNavigation.getByRole("link", { name: "برای دانش‌آموز", exact: true })).toBeVisible();
  await expect(mobileNavigation.getByRole("link", { name: "برای معلم", exact: true })).toBeVisible();

  const horizontalOverflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
  );
  expect(horizontalOverflow).toBe(false);
});

test("issue 128 keeps product-foundation navigation and actions usable on mobile", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/curriculum");

  const productNavigation = page.getByRole("navigation", { name: "ناوبری محصول" });
  await expect(
    productNavigation.getByRole("link", { name: "فهمیو چطور کار می‌کند", exact: true }),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "تغییر زبان به انگلیسی" })).toBeVisible();
  await expect(page.getByRole("link", { name: "ورود", exact: true })).toBeVisible();

  const horizontalOverflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
  );
  expect(horizontalOverflow).toBe(false);
});

test("issue 128 preserves keyboard focus visibility on public controls", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");

  const focused = page.locator(":focus-visible");
  await expect(focused).toBeVisible();
});