import { expect, test } from "@playwright/test";

const SCREENSHOTS = "../../docs/screenshots";

test.beforeEach(({ page }) => {
  // Any browser error fails the test.
  page.on("pageerror", (error) => {
    throw error;
  });
  page.on("console", (message) => {
    if (message.type() === "error") throw new Error(message.text());
  });
});

test("a player can split the budget with the keyboard and see an honest result", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Split equally" }).click();
  const katy = page.getByLabel("Spend in Katy");
  await katy.focus();
  await katy.press("ArrowLeft");
  await expect(page.getByText("$100 left.")).toBeVisible();
  await page.waitForTimeout(800); // let the entrance motion finish
  await page.screenshot({ path: `${SCREENSHOTS}/play.png` });

  await page.getByRole("button", { name: "Run 1,000 months" }).click();

  await expect(page.locator("#verdict")).toBeFocused();
  await page.waitForTimeout(1_200);
  await page.screenshot({ path: `${SCREENSHOTS}/result.png` });
});

test("the dashboard shows unspent money at $15,000 and explains itself", async ({ page }) => {
  await page.goto("/dashboard");
  await page.getByRole("button", { name: "$15,000" }).click();
  await expect(page.getByText("Keep $3,000 unspent")).toBeVisible();
  await page.waitForTimeout(1_200);
  await page.screenshot({ path: `${SCREENSHOTS}/dashboard.png`, fullPage: true });

  await page.getByRole("button", { name: /Why .* for Katy/ }).click();
  await expect(page.getByRole("dialog")).toContainText("Crew limit");
  await page.waitForTimeout(800);
  await page.screenshot({ path: `${SCREENSHOTS}/why.png` });
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toBeHidden();
});

test("every page shows the synthetic data badge and the disclaimer", async ({ page }) => {
  for (const path of ["/", "/dashboard", "/about"]) {
    await page.goto(path);
    await expect(page.getByText("Synthetic demo data")).toBeVisible();
    await expect(page.getByText("Not affiliated with or built by JWeis")).toBeVisible();
  }
  await expect(page.getByRole("heading", { name: "Limits", exact: true })).toBeVisible();
});
