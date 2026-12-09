import { expect, test } from "@playwright/test";

const topic = "/genetics/topic09/";

test("contents and saved links reveal their problem sets", async ({ page }) => {
  await page.goto(topic);
  const contents = page.getByRole("navigation", { name: "Contents" });
  const first = page.locator(".topic-section-banks").first();
  const deletion = page.locator("#chapter-section-deletion-mapping + details");
  await expect(first.getByRole("button", { name: "Show another question" })).toBeVisible();
  await expect(deletion.getByRole("heading").first()).toBeHidden();

  const jump = contents.getByRole("link", { name: "9.3 Deletion Mapping", exact: true });
  await jump.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "9.3 Deletion Mapping", exact: true })).toBeFocused();
  await expect(deletion.getByRole("heading", { name: /^9\.3\.1 Gene Order/ })).toBeVisible();

  const bankAnchor = "gametes-from-balanced-translocation-segregation";
  await page.goto(`${topic}#${bankAnchor}`);
  await expect(page.locator(`#${bankAnchor}`)).toBeInViewport();

  const download = "polyploid-gametes-button-container";
  await page.goto(`${topic}#${download}`);
  const bankLink = page.locator(`#${download}`).getByRole("link", { name: "Download BBQ Text" });
  await expect(bankLink).toBeInViewport();
  const saved = page.waitForEvent("download");
  await bankLink.click();
  expect((await saved).suggestedFilename()).toBe("bbq-polyploid-gametes-questions.txt");
});

test("practice opens the next section before advancing", async ({ page }) => {
  // Use real page placements with deterministic bank content for the graded transition.
  await page.goto(topic);
  const prior = page.locator(".topic-section-banks").first().locator(".qpm-selftest[data-bbq]").last();
  const next = page.locator("#chapter-section-cytogenetic-notation + details .qpm-selftest").first();
  const priorBank = await prior.getAttribute("data-bbq");
  await page.route(`**/${priorBank}`, (route) =>
    route.fulfill({ body: "MC\tSection boundary fixture\tRight\tCorrect\tWrong\tIncorrect\n" }));
  await expect(next).toBeHidden();
  await prior.getByRole("button", { name: "Show practice question" }).click();
  await prior.getByRole("radio", { name: "Right" }).check();
  await prior.getByRole("button", { name: "Check Answer" }).click();
  await expect(next).toBeFocused();
  await expect(next.getByRole("button", { name: "Show another question" })).toBeVisible();
});
