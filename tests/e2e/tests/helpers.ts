import { expect, Page } from "@playwright/test";

/** Desktop and tablet show the "Modules" sidebar; phones show a bottom tab bar plus an "All modules" sheet. */
const isPhone = (page: Page) => (page.viewportSize()?.width ?? 1280) <= 820;

export async function login(page: Page, email = "owner@demo.in") {
  await page.goto("/");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("Demo@1234");
  await page.getByRole("button", { name: "Sign in" }).click();
  const navName = isPhone(page) ? "Quick navigation" : "Modules";
  await expect(page.getByRole("navigation", { name: navName })).toBeVisible();
}

export async function nav(page: Page, name: string) {
  if (!isPhone(page)) {
    await page.getByRole("navigation", { name: "Modules" }).getByRole("link", { name }).click();
    return;
  }
  await page.getByRole("navigation", { name: "Quick navigation" }).getByRole("button", { name: "More" }).click();
  await page.getByRole("dialog", { name: "All modules" }).getByRole("link", { name }).click();
}

/** An order line's item cell (the quantity input also carries the item name in its label). */
export const itemCell = (page: Page, name: string) => page.getByRole("cell", { name: new RegExp("^" + name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")) });

export const toast = (page: Page) => page.getByRole("status");
