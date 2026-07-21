import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await expect.poll(async () => {
    try { return (await page.request.get("http://127.0.0.1:8100/health/live")).status(); }
    catch { return 0; }
  }, { timeout: 30_000 }).toBe(200);
  await page.goto("/auth/login");
  await page.locator('input[type="email"]').fill("demo@example.com");
  await page.locator('input[type="password"]').fill("Demo123!");
  await page.locator('button[type="submit"], form button').last().click();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
});

test("login, restore session and navigate through real API pages", async ({ page }) => {
  await page.reload();
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
  for (const [link, heading] of [["Channels", "Channels"], ["Videos", "Video"], ["Threads", "Threads"], ["Followers", "Followers"]] as const) {
    await page.getByRole("link", { name: link, exact: true }).click();
    await expect(page.getByRole("heading", { name: heading, exact: true })).toBeVisible();
  }
});

test("create a report job and observe its persisted status", async ({ page }) => {
  await page.getByRole("link", { name: "Reports", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Báo cáo" })).toBeVisible();
  await page.getByRole("button", { name: /Tạo báo cáo/ }).click();
  await expect(page.locator("tbody tr").first()).toContainText(/video/i);
  await expect(page.locator("tbody tr").first()).toContainText(/queued|running|done/i);
});

test("admin can open the staff invitation workflow", async ({ page }) => {
  await page.getByRole("link", { name: "Settings", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Cài đặt" })).toBeVisible();
  await page.getByRole("button", { name: /Mời nhân sự/ }).click();
  await expect(page.getByRole("heading", { name: "Mời nhân sự" })).toBeVisible();
  await expect(page.getByLabel("Email")).toBeVisible();
  await expect(page.getByLabel("Mật khẩu tạm")).toBeVisible();
});
