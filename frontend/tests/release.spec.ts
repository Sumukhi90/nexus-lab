import { test, expect } from "@playwright/test";
import { mkdirSync } from "node:fs";

test("authenticated Demo release journey", async ({ page }) => {
  const email = `qa-${Date.now()}@example.com`;
  const password = "release-qa-password";

  await page.goto("/");
  await expect(page.getByText("Model Arena", { exact: true }).first()).toBeVisible();

  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByRole("button", { name: "Create a new account" }).click();
  await page.getByLabel("Display name").fill("QA Researcher");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("button", { name: "QA" })).toBeVisible();

  await page.getByLabel("Common prompt").fill("Explain controlled AI reliability.");
  await page.getByRole("button", { name: /Run comparison/ }).click();
  await expect(page.getByText("[DEMO PROVIDER", { exact: false }).first()).toBeVisible();
  const saveResponse = page.waitForResponse((response) =>
    response.url().includes("/api/v1/arena/save")
  );
  await page.getByRole("button", { name: "Save comparison" }).click();
  const save = await saveResponse;
  expect(save.status()).toBe(200);
  await expect(page.getByText("Comparison saved to experiment history")).toBeVisible();

  await page.getByRole("button", { name: /Agent Studio/ }).click();
  await page.getByLabel("Task").fill("Explain reliability engineering.");
  await page.getByRole("button", { name: /Run workflow/ }).click();
  await expect(page.getByText("research", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("evaluation", { exact: true }).first()).toBeVisible();

  await page.getByRole("button", { name: /Experiments/ }).click();
  await page.getByLabel("Name").fill("Browser QA Experiment");
  await page.getByRole("button", { name: /Create experiment/ }).click();
  await expect(page.getByText("Browser QA Experiment")).toBeVisible();

  await page.getByRole("button", { name: /Safety Lab/ }).click();
  await page.getByRole("button", { name: /Run safety suite/ }).click();
  await expect(page.getByText("synthetic tests", { exact: false })).toBeVisible();

  await page.getByRole("button", { name: /Benchmarks/ }).click();
  await page.locator('input[type="file"]').setInputFiles({
    name: "qa-benchmark.json",
    mimeType: "application/json",
    buffer: Buffer.from(JSON.stringify([
      { id: "qa-1", category: "demo", prompt: "QA prompt", expected_answer: "QA answer" },
    ])),
  });
  await expect(page.getByText("1 validated cases imported")).toBeVisible();
  await page.getByRole("button", { name: /Run demo benchmark/ }).click();
  await expect(page.getByText("DEMO RUN")).toBeVisible();
  const downloadPromise = page.waitForEvent("download");
  await page.getByText("Export synthetic dataset CSV").click();
  await downloadPromise;

  await page.getByTitle("Sign out").click();
  await expect(page.getByRole("button", { name: "Sign in" })).toBeVisible();

  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("dialog", { name: "Sign in to continue" })
    .getByRole("button", { name: /Sign in/ })
    .click();
  await expect(page.getByRole("button", { name: "QA" })).toBeVisible();
  await page.reload();
  await expect(page.getByRole("button", { name: "QA" })).toBeVisible();

  mkdirSync("../docs/screenshots", { recursive: true });
  await page.screenshot({ path: "../docs/screenshots/nexus-lab-release.png", fullPage: true });
});

test("mobile navigation and authentication state", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Model Arena" })).toBeVisible();
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("dialog", { name: "Sign in to continue" })).toBeVisible();
});
